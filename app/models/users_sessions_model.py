from datetime import datetime, timezone
from sqlmodel import SQLModel, Field


class UserSession(SQLModel, table=True):
    __tablename__ = "users_sessions"
    session_id: int | None = Field(default=None,primary_key=True)
    user_id: int = Field(foreign_key="users.user_id",index=True)
    access_token_hash: str
    refresh_token_hash: str
    access_expires_at: datetime
    refresh_expires_at: datetime
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    revoked_at: datetime | None = None