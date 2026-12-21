from asyncio import CancelledError, sleep
from logging import getLogger

from aiogram import Bot

from models.board_game import CheckersGame, ChessGame
from services.table_message import publish_table, table_token

log = getLogger(__name__)
WATCH_INTERVAL = 2
_seen: dict[tuple[str, int], str] = {}


async def run_table_watch(bot: Bot) -> None:
    while True:
        try:
            await sync_open_tables(bot)
        except CancelledError:
            raise
        except Exception:
            log.exception("Mini ilova xabarini yangilab bo'lmadi")
        await sleep(WATCH_INTERVAL)


async def sync_open_tables(bot: Bot) -> None:
    for game_type, model in (("chess", ChessGame), ("checkers", CheckersGame)):
        games = await model.filter(status__in=["lobby", "active"]).prefetch_related(
            "white_player", "black_player", "winner"
        )
        open_ids = set()
        for game in games:
            if game.status != "lobby" and not game.white_joined and not game.black_joined:
                continue
            open_ids.add(game.id)
            token = table_token(game_type, game)
            key = (game_type, game.id)
            if _seen.get(key) == token:
                continue
            try:
                await publish_table(bot, game_type, game)
            except Exception:
                log.exception("O'yin xabarini yangilab bo'lmadi: %s %s", game_type, game.id)
                continue
            _seen[key] = token

        for key in [item for item in _seen if item[0] == game_type and item[1] not in open_ids]:
            game = await model.get(id=key[1]).prefetch_related("white_player", "black_player", "winner")
            token = table_token(game_type, game)
            if _seen.get(key) != token:
                try:
                    await publish_table(bot, game_type, game)
                except Exception:
                    log.exception("Tugagan o'yin xabarini yangilab bo'lmadi: %s %s", game_type, game.id)
            _seen.pop(key, None)
