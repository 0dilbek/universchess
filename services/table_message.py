from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import Config
from services.users import user_mention


def miniapp_link(startapp: str) -> str | None:
    username = Config.BOT_USERNAME
    short_name = Config.WEBAPP_SHORT_NAME
    if username and short_name:
        return f"https://t.me/{username}/{short_name}?startapp={startapp}"
    if Config.WEBAPP_URL:
        return f"{Config.WEBAPP_URL}/?startapp={startapp}"
    return None


def game_startapp(game_type: str, game_id: int) -> str:
    prefix = "c" if game_type == "checkers" else "h"
    return f"{prefix}{game_id}"


def _name(user) -> str:
    if not user:
        return "O'yinchi"
    return " ".join(user_mention(user).split()) or "O'yinchi"


def table_caption(game_type: str, game) -> str:
    title = "Shashka" if game_type == "checkers" else "Shaxmat"
    status = game.status
    if status == "lobby":
        joined = []
        if game.white_joined:
            joined.append(_name(game.white_player))
        if game.black_joined:
            joined.append(_name(game.black_player))
        if len(joined) == 0:
            body = "Ikkalasini kutyapmiz."
        elif len(joined) == 1:
            body = f"{joined[0]} kirdi.\nIkkinchisini kutyapmiz."
        else:
            body = "O'yin boshlandi."
    elif status == "active":
        body = "O'yin boshlandi."
    elif status == "draw":
        body = "Durang."
    elif status == "cancelled":
        body = "Bekor qilindi."
    elif status in {"white_won", "black_won"}:
        body = f"{_name(game.winner)} g'olib."
    else:
        body = "Tugadi."
    return f"{title}\n{body}"


def table_keyboard(game_type: str, game):
    url = miniapp_link(game_startapp(game_type, game.id))
    if not url:
        return None
    waiting = game.status == "lobby" and not (game.white_joined and game.black_joined)
    label = "Kirish" if waiting else "Kuzatish"
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text=label, url=url)
    return keyboard.as_markup()


def table_token(game_type: str, game) -> str:
    waiting = game.status == "lobby" and not (game.white_joined and game.black_joined)
    return f"{table_caption(game_type, game)}|{('Kirish' if waiting else 'Kuzatish')}"


async def publish_table(bot, game_type: str, game) -> None:
    markup = table_keyboard(game_type, game)
    if markup is None:
        return
    kwargs = {"text": table_caption(game_type, game), "reply_markup": markup}
    if game.inline_message_id:
        kwargs["inline_message_id"] = game.inline_message_id
    elif game.chat_id and game.message_id:
        kwargs["chat_id"] = game.chat_id
        kwargs["message_id"] = game.message_id
    else:
        return
    from services.telegram_safe import edit_bot_message_text

    await edit_bot_message_text(bot, **kwargs)
