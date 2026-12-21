from pathlib import Path

from tortoise import Tortoise
from config import Config


def ensure_sqlite_parent_dir(db_url: str) -> None:
    if not db_url.startswith("sqlite://"):
        return

    filename = db_url.removeprefix("sqlite://")
    if filename in {"", ":memory:"}:
        return

    parent = Path(filename).expanduser().parent
    if str(parent) != ".":
        parent.mkdir(parents=True, exist_ok=True)


async def init_db():
    ensure_sqlite_parent_dir(Config.DATABASE_URL)
    await Tortoise.init(
        db_url=Config.DATABASE_URL,
        modules={'models': ['models.user', 'models.board_game']},
    )
    await Tortoise.generate_schemas()
    await ensure_inline_message_columns()


async def ensure_column(table: str, column: str, sqlite_ddl: str, postgres_ddl: str) -> None:
    connection = Tortoise.get_connection("default")
    is_sqlite = Config.DATABASE_URL.startswith("sqlite://")
    try:
        if is_sqlite:
            await connection.execute_script(f'ALTER TABLE "{table}" ADD COLUMN "{column}" {sqlite_ddl};')
        else:
            await connection.execute_script(
                f'ALTER TABLE "{table}" ADD COLUMN IF NOT EXISTS "{column}" {postgres_ddl};'
            )
    except Exception as exc:
        message = str(exc).lower()
        if "duplicate column" not in message and "already exists" not in message:
            raise


async def ensure_inline_message_columns() -> None:
    for table in ("chessgame", "checkersgame"):
        await ensure_column(table, "inline_message_id", "VARCHAR(255)", "VARCHAR(255)")
        await ensure_column(table, "white_joined", "INT NOT NULL DEFAULT 0", "boolean NOT NULL DEFAULT false")
        await ensure_column(table, "black_joined", "INT NOT NULL DEFAULT 0", "boolean NOT NULL DEFAULT false")
    await ensure_column("checkersprofile", "equipped_skin_slug", "VARCHAR(40)", "varchar(40)")
