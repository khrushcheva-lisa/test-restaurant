from sqlmodel import SQLModel, Field


class StatusOrder(SQLModel, table=True):
    __tablename__ = "statuses_orders"

    # Внешние ключи и seed.py обращаются именно к status_id.
    status_id: int | None = Field(default=None, primary_key=True)
    name: str
