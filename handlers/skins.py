import json

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from tortoise import Tortoise

from config import Config
from services.telegram_safe import answer_callback

router = Router()


def _placeholders(count: int, dialect: str) -> list[str]:
    if dialect == "postgres":
        return [f"${index}" for index in range(1, count + 1)]
    return ["?"] * count


async def _close_reviews(bot, raw: str, text: str) -> None:
    try:
        messages = json.loads(raw or "[]")
    except json.JSONDecodeError:
        messages = []
    if not isinstance(messages, list):
        return
    for item in messages:
        if not isinstance(item, dict):
            continue
        chat_id = item.get("chat_id")
        message_id = item.get("message_id")
        if not chat_id or not message_id:
            continue
        try:
            if item.get("photo"):
                await bot.edit_message_caption(
                    chat_id=int(chat_id),
                    message_id=int(message_id),
                    caption=text,
                    reply_markup=None,
                )
            else:
                await bot.edit_message_text(
                    chat_id=int(chat_id),
                    message_id=int(message_id),
                    text=text,
                    reply_markup=None,
                )
        except TelegramBadRequest:
            continue


@router.callback_query(F.data.regexp(r"^bg:skin:(yes|no):\d+$"))
async def review_skin(callback):
    if callback.from_user.id not in Config.admin_ids():
        await answer_callback(callback, "Ruxsat yo'q.", show_alert=True)
        return
    _, _, decision, skin_text = callback.data.split(":")
    skin_id = int(skin_text)
    approved = decision == "yes"
    try:
        connection = Tortoise.get_connection("default")
        dialect = connection.capabilities.dialect
        where = _placeholders(1, dialect)[0]
        rows = await connection.execute_query_dict(
            f'''SELECT k.name, k.status, k.review_messages, u.user_id AS tid
                FROM kingskin k
                LEFT JOIN "user" u ON u.id = k.creator_id
                WHERE k.id = {where}''',
            [skin_id],
        )
        if not rows:
            await answer_callback(callback, "Logo topilmadi.", show_alert=True)
            return
        marks = _placeholders(3, dialect)
        active = approved if dialect == "postgres" else int(approved)
        status = "approved" if approved else "rejected"
        updated, _ = await connection.execute_query(
            f'''UPDATE kingskin
                SET status = {marks[0]}, is_active = {marks[1]}
                WHERE id = {marks[2]} AND status = 'pending' ''',
            [status, active, skin_id],
        )
    except Exception:
        await answer_callback(callback, "Hozir tasdiqlab bo'lmadi.", show_alert=True)
        return
    name = rows[0]["name"]
    if not updated:
        fresh = await connection.execute_query_dict(
            f'''SELECT k.name, k.status, k.review_messages, u.user_id AS tid
                FROM kingskin k
                LEFT JOIN "user" u ON u.id = k.creator_id
                WHERE k.id = {where}''',
            [skin_id],
        )
        if fresh:
            rows = fresh
            name = rows[0]["name"]
            approved = rows[0].get("status") == "approved"
    text = f"{'Tasdiqlandi' if approved else 'Rad etildi'}.\n{name}"
    await _close_reviews(callback.bot, rows[0].get("review_messages") or "", text)
    if not updated:
        await answer_callback(callback, "Allaqachon ko'rib chiqilgan.", show_alert=True)
        return
    creator_id = rows[0].get("tid")
    if creator_id:
        note = "Logongiz fan bazaga chiqdi." if approved else "Logo rad etildi."
        try:
            await callback.bot.send_message(int(creator_id), f"{note}\n{name}")
        except TelegramBadRequest:
            pass
    await answer_callback(callback, "Tayyor.")
