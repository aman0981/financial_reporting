from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from passlib.context import CryptContext
from passlib.handlers.bcrypt import bcrypt
from sqlalchemy.sql import func
from . import Base

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String(255), nullable=True)
    is_deleted = Column(Boolean, default= False)
    is_active = Column(Boolean , default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_on = Column(DateTime(timezone=True), onupdate=func.now())
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    updated_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    def set_password(self, password: str) -> None:
        # Truncate to 72 bytes, then decode back (ignoring partial chars if any)
        truncated_bytes = password.encode("utf-8")[:72]
        truncated = truncated_bytes.decode("utf-8", errors="ignore")
        self.hashed_password = pwd_context.hash(truncated)

    def verify_password(self, password: str) -> bool:
        truncated_bytes = password.encode("utf-8")[:72]
        truncated = truncated_bytes.decode("utf-8", errors="ignore")
        return pwd_context.verify(truncated, self.hashed_password)



