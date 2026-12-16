import hashlib
from datetime import datetime

from sqlalchemy import DateTime, JSON, LargeBinary, String, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class SourceDocument(Base):
    __tablename__ = "source_documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_name: Mapped[str] = mapped_column(String(120), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    media_type: Mapped[str] = mapped_column(String(120), nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    byte_size: Mapped[int] = mapped_column(nullable=False)
    document_kind: Mapped[str] = mapped_column(String(32), nullable=False)
    filing_period: Mapped[str | None] = mapped_column(String(32))
    source_url: Mapped[str | None] = mapped_column(String(1000))
    payload: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    extracted_facts: Mapped[list[dict] | None] = mapped_column(JSON)
    parser_version: Mapped[str | None] = mapped_column(String(32))
    archived_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


def document_digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()
