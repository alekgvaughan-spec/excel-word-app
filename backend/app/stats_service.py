from collections import defaultdict
from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Entry, ExportLog


def friday_week_start(d: date) -> date:
    wd = d.weekday()
    offset = (wd - 4) % 7
    return d - timedelta(days=offset)


def week_label(ws: date) -> str:
    we = ws + timedelta(days=6)
    return f"{ws.isoformat()}–{we.isoformat()}"


def category_bucket(name: str) -> str:
    n = name.lower()
    if "tehnisk" in n and "noteikum" in n:
        return "Tehnisko noteikumu pieprasījumi"
    if "atzin" in n:
        return "Atzinumi"
    return "Citi"


def import_stats(db: Session) -> dict:
    rows = (
        db.execute(
            select(Entry.category, func.count(Entry.id))
            .where(Entry.status != "deleted")
            .group_by(Entry.category)
        )
        .all()
    )
    by_cat: dict[str, int] = defaultdict(int)
    total = 0
    for cat, cnt in rows:
        key = category_bucket(cat or "")
        by_cat[key] += cnt
        total += cnt
    return {"total_records": total, "by_category": dict(by_cat)}


def export_stats(db: Session) -> dict:
    rows = db.execute(
        select(ExportLog.category, func.count(ExportLog.id)).group_by(ExportLog.category)
    ).all()
    by_cat: dict[str, int] = defaultdict(int)
    total = 0
    for cat, cnt in rows:
        key = category_bucket(cat or "")
        by_cat[key] += cnt
        total += cnt
    return {"total_exports": total, "by_category": dict(by_cat)}


def exports_per_week_category(db: Session) -> list[dict]:
    logs = db.execute(select(ExportLog.created_at, ExportLog.category)).all()
    grid: dict[tuple[str, str], int] = defaultdict(int)
    for created_at, cat in logs:
        if created_at is None:
            continue
        d = created_at.date() if isinstance(created_at, datetime) else created_at
        ws = friday_week_start(d)
        wl = week_label(ws)
        bucket = category_bucket(cat or "")
        grid[(wl, bucket)] += 1

    out: list[dict] = []
    for (wl, bucket), cnt in sorted(grid.items()):
        out.append({"week": wl, "category": bucket, "count": cnt})
    return out


def exported_entry_count(db: Session) -> int:
    return db.execute(select(func.count(Entry.id)).where(Entry.status == "exported")).scalar_one()
