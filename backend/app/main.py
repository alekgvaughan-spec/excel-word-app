import re
from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db, init_db
from app.excel_service import (
    objekts_adrese_for_filename,
    process_excel_bytes,
    symbol_for_category,
)
from app.models import AppSetting, Entry, ExportLog
from app.schemas import (
    DeleteConfirm,
    EntryOut,
    GenerateIn,
    GenerateOut,
    SettingsIn,
    SettingsOut,
    StatsOut,
    TemplateInfo,
    UploadResult,
)
from app.stats_service import (
    export_stats,
    exported_entry_count,
    exports_per_week_category,
    import_stats,
)
from app.word_service import render_docx

SETTINGS_KEY_TEMPLATES = "templates_dir"

app = FastAPI(title="Excel to Word export")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup():
    init_db()
    from docx import Document

    ex = settings.templates_dir / "piemers.docx"
    if not ex.exists():
        ex.parent.mkdir(parents=True, exist_ok=True)
        doc = Document()
        doc.add_paragraph(
            "Veidnes piemērs. Vietturi: {{ objekts }}, {{ adrese }}, {{ column_6 }}, {{ category }}, {{ entry_id }}."
        )
        doc.save(str(ex))


def _templates_root(db: Session) -> Path:
    row = db.execute(select(AppSetting).where(AppSetting.key == SETTINGS_KEY_TEMPLATES)).scalars().first()
    if row and row.value:
        return Path(row.value)
    return settings.templates_dir


def _set_templates_root(db: Session, path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    row = db.execute(select(AppSetting).where(AppSetting.key == SETTINGS_KEY_TEMPLATES)).scalars().first()
    if row:
        row.value = str(path.resolve())
    else:
        db.add(AppSetting(key=SETTINGS_KEY_TEMPLATES, value=str(path.resolve())))
    db.commit()


def _safe_filename_part(s: str, max_len: int = 80) -> str:
    s = re.sub(r'[<>:"/\\|?*\n\r\t]', "_", s).strip()
    s = re.sub(r"\s+", "_", s)
    return s[:max_len] if len(s) > max_len else s


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/settings", response_model=SettingsOut)
def get_settings(db: Session = Depends(get_db)):
    return SettingsOut(templates_dir=str(_templates_root(db).resolve()))


@app.put("/api/settings", response_model=SettingsOut)
def put_settings(body: SettingsIn, db: Session = Depends(get_db)):
    p = Path(body.templates_dir).expanduser()
    _set_templates_root(db, p)
    return SettingsOut(templates_dir=str(p.resolve()))


@app.post("/api/upload", response_model=UploadResult)
async def upload_excel(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith((".xlsx", ".xlsm")):
        raise HTTPException(400, detail="Nepieciešams .xlsx fails.")
    content = await file.read()
    rows, errs = process_excel_bytes(content)
    if errs:
        return UploadResult(imported=0, updated=0, errors=errs)

    imported = 0
    updated = 0
    for rec in rows:
        existing = db.execute(select(Entry).where(Entry.entry_id == rec["entry_id"])).scalars().first()
        if existing:
            for k, v in rec.items():
                setattr(existing, k, v)
            existing.status = "new"
            updated += 1
        else:
            db.add(Entry(**rec, status="new"))
            imported += 1
    db.commit()
    return UploadResult(imported=imported, updated=updated, errors=[])


@app.get("/api/entries", response_model=list[EntryOut])
def list_entries(db: Session = Depends(get_db)):
    q = (
        select(Entry)
        .where(Entry.status != "deleted")
        .order_by(Entry.created_at.desc())
    )
    rows = db.execute(q).scalars().all()
    return rows


@app.get("/api/entries/{entry_id}", response_model=EntryOut)
def get_entry(entry_id: int, db: Session = Depends(get_db)):
    e = db.execute(select(Entry).where(Entry.entry_id == entry_id)).scalars().first()
    if not e:
        raise HTTPException(404, detail="Ieraksts nav atrasts.")
    return e


@app.get("/api/templates", response_model=list[TemplateInfo])
def list_templates(db: Session = Depends(get_db)):
    root = _templates_root(db)
    if not root.exists():
        return []
    out: list[TemplateInfo] = []
    for p in sorted(root.glob("*.docx")):
        if p.name.startswith("~$"):
            continue
        out.append(TemplateInfo(name=p.name, path=str(p)))
    return out


@app.post("/api/generate", response_model=GenerateOut)
def generate_word(body: GenerateIn, db: Session = Depends(get_db)):
    entry = db.execute(select(Entry).where(Entry.entry_id == body.entry_id)).scalars().first()
    if not entry or entry.status == "deleted":
        raise HTTPException(404, detail="Ieraksts nav atrasts.")

    root = _templates_root(db)
    template_path = root / body.template_name
    if not template_path.is_file() or not str(template_path.resolve()).startswith(str(root.resolve())):
        raise HTTPException(400, detail="Veidne nav atrasta.")

    sym = symbol_for_category(entry.category)
    oa = _safe_filename_part(objekts_adrese_for_filename(entry.objekts))
    base = f"{sym}_{_safe_filename_part(entry.column_6)}_{oa}".strip("_")
    if not base.endswith(".docx"):
        file_name = f"{base}.docx"
    else:
        file_name = base

    out_path = settings.generated_dir / file_name
    if out_path.exists():
        stem = out_path.stem
        for i in range(1, 1000):
            cand = settings.generated_dir / f"{stem}_{i}.docx"
            if not cand.exists():
                out_path = cand
                file_name = cand.name
                break

    render_docx(template_path, entry, out_path)

    entry.status = "exported"
    db.add(
        ExportLog(
            entry_id=entry.entry_id,
            object_name=entry.objekts,
            category=entry.category,
            template_name=body.template_name,
            output_file_name=file_name,
        )
    )
    db.commit()

    return GenerateOut(file_name=file_name, download_path=f"/api/download/{file_name}")


@app.get("/api/download/{file_name}")
def download_file(file_name: str):
    safe = Path(file_name).name
    path = settings.generated_dir / safe
    if not path.is_file():
        raise HTTPException(404, detail="Fails nav atrasts.")
    return FileResponse(path, filename=safe, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")


@app.post("/api/entries/after-export")
def after_export(body: DeleteConfirm, db: Session = Depends(get_db)):
    ent = db.execute(select(Entry).where(Entry.entry_id == body.entry_id)).scalars().first()
    if not ent:
        raise HTTPException(404, detail="Ieraksts nav atrasts.")
    if body.delete_confirmed:
        ent.status = "deleted"
        db.commit()
    return {"ok": True}


@app.get("/api/stats", response_model=StatsOut)
def stats(db: Session = Depends(get_db)):
    imp = import_stats(db)
    exp = export_stats(db)
    per_week = exports_per_week_category(db)
    return StatsOut(
        import_stats=imp,
        export_stats=exp,
        exports_per_week=per_week,
        exported_records_count=exported_entry_count(db),
    )
