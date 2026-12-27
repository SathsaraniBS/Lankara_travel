"""sync schema with models

Revision ID: f1a2b3c4d5e6
Revises: e7f74b81ef24
"""
import sqlalchemy as sa
from alembic import op

from database import Base
import models  # noqa: F401

revision = "f1a2b3c4d5e6"
down_revision = "e7f74b81ef24"
branch_labels = None
depends_on = None


def _default_for(column):
    """SQL literal used to fill existing rows when adding a NOT NULL column."""
    t = column.type
    default = column.default.arg if column.default is not None and column.default.is_scalar else None
    if isinstance(t, sa.Boolean):
        return "true" if default in (None, True) else "false"
    if isinstance(t, (sa.Integer, sa.Float)):
        return str(default if default is not None else 0)
    if isinstance(t, sa.DateTime):
        return "now()"
    if isinstance(t, sa.JSON):
        return "'[]'"
    text = default if isinstance(default, str) else ""
    return "'" + text.replace("'", "''") + "'"


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # The old group_trips table (text id) cannot be converted in place.
    # Keep it (and its data) as group_trips_legacy and create a new one.
    if insp.has_table("group_trips"):
        cols = {c["name"]: c for c in insp.get_columns("group_trips")}
        if not isinstance(cols["id"]["type"], sa.Uuid):
            op.rename_table("group_trips", "group_trips_legacy")
            op.execute("ALTER TABLE group_trips_legacy RENAME CONSTRAINT group_trips_pkey TO group_trips_legacy_pkey")
            for name in ("id", "location", "trip_type"):
                op.execute(f"DROP INDEX IF EXISTS ix_group_trips_{name}")

    # Create every table that does not exist yet
    Base.metadata.create_all(bind, checkfirst=True)

    insp = sa.inspect(bind)
    added = {}
    for table in Base.metadata.sorted_tables:
        existing = {c["name"]: c for c in insp.get_columns(table.name)}

        for column in table.columns:
            if column.name in existing:
                continue
            server_default = None
            if not column.nullable:
                server_default = sa.text(_default_for(column))
            op.add_column(
                table.name,
                sa.Column(column.name, column.type, nullable=column.nullable,
                          server_default=server_default),
            )
            added.setdefault(table.name, set()).add(column.name)

        # Old columns that the models no longer use must not block inserts
        model_columns = {c.name for c in table.columns}
        for name, info in existing.items():
            if name not in model_columns and not info["nullable"]:
                op.alter_column(table.name, name, nullable=True)

    # Carry data over from the old hotel columns
    if "title" in added.get("hotels", set()):
        old = {c["name"] for c in sa.inspect(bind).get_columns("hotels")}
        if {"name", "city", "price_per_night"} <= old:
            op.execute(
                "UPDATE hotels SET title = name, location = city, "
                "price_lkr = round(price_per_night)::int"
            )


def downgrade() -> None:
    raise NotImplementedError("Restore from a database backup instead.")
