from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AppSetting(Base):
    __tablename__ = "app_settings"

    key: Mapped[str] = mapped_column(String(128), primary_key=True)
    value: Mapped[str] = mapped_column(String(2048), default="")


class Entry(Base):
    __tablename__ = "entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entry_id: Mapped[int] = mapped_column(Integer, unique=True, index=True)
    column_2: Mapped[str] = mapped_column(String(4096), default="")
    column_3: Mapped[str] = mapped_column(String(4096), default="")
    column_4: Mapped[str] = mapped_column(String(4096), default="")
    column_5: Mapped[str] = mapped_column(String(4096), default="")
    column_6: Mapped[str] = mapped_column(String(4096), default="")
    adrese: Mapped[str] = mapped_column(String(4096), default="")
    objekts: Mapped[str] = mapped_column(String(4096), default="")
    category: Mapped[str] = mapped_column(String(512), default="")
    status: Mapped[str] = mapped_column(String(32), default="new", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    export_logs: Mapped[list["ExportLog"]] = relationship(
        "ExportLog", back_populates="entry", foreign_keys="ExportLog.entry_id"
    )


class ExportLog(Base):
    __tablename__ = "export_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entry_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("entries.entry_id"), index=True
    )
    object_name: Mapped[str] = mapped_column(String(4096), default="")
    category: Mapped[str] = mapped_column(String(512), default="")
    template_name: Mapped[str] = mapped_column(String(512), default="")
    output_file_name: Mapped[str] = mapped_column(String(1024), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    entry: Mapped["Entry | None"] = relationship(
        "Entry", back_populates="export_logs", foreign_keys=[entry_id]
    )
