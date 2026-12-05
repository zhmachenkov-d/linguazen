from pathlib import Path

from alembic.config import Config

from alembic import command

_ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


def alembic_config() -> Config:
    return Config(str(_ALEMBIC_INI))


def upgrade_to_head() -> None:
    command.upgrade(alembic_config(), "head")