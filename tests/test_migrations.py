"""Migrations must build the same tables the models describe."""

from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, inspect

from alembic import command
from app.db.base import Base


def _config(url: str) -> Config:
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", url)
    return cfg


def test_upgrade_matches_models_and_downgrade_works(tmp_path):
    url = f"sqlite:///{tmp_path / 'migrate.db'}"
    cfg = _config(url)

    command.upgrade(cfg, "head")
    engine = create_engine(url)
    with engine.connect() as conn:
        assert {"users", "lists", "items"} <= set(inspect(conn).get_table_names())
        # No differences between the migrated database and the models.
        diff = compare_metadata(MigrationContext.configure(conn), Base.metadata)
        assert diff == [], diff

    command.downgrade(cfg, "base")
    with engine.connect() as conn:
        assert not {"users", "lists", "items"} & set(inspect(conn).get_table_names())
    engine.dispose()
