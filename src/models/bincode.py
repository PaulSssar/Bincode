from datetime import datetime
from typing import Optional

from sqlalchemy import String, func
from sqlalchemy.dialects.postgresql import TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from db.connection import Base


class BinCode(Base):
    __tablename__ = 'bincodes'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    bin: Mapped[str] = mapped_column(String(8), unique=True, index=True)
    card_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    level: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    country: Mapped[str] = mapped_column(String(200), nullable=True)
    payment_system: Mapped[str] = mapped_column(String(50), nullable=True)
    bank: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    is_synced: Mapped[bool] = mapped_column(default=False)
    valid: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        server_default=func.now(),
        server_onupdate=func.now()
    )

    def __str__(self):
        return self.bin
