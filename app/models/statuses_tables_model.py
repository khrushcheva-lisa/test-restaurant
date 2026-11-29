from sqlmodel import SQLModel, Field


class StatusTable(SQLModel, table=True):
    __tablename__ = "statuses_tables"

    # Внешние ключи и seed.py обращаются именно к status_id.
    status_id: int | None = Field(default=None, primary_key=True)
    name: str
