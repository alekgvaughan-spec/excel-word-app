import re
from pathlib import Path

from docx import Document

from app.models import Entry


def _replace_in_paragraph(paragraph, mapping: dict[str, str]) -> None:
    full = paragraph.text
    if not full or "{{" not in full:
        return

    def repl(m: re.Match) -> str:
        key = m.group(1).strip()
        return mapping.get(key, m.group(0))

    new_text = re.sub(r"\{\{([^}]+)\}\}", repl, full)
    if new_text != full:
        for r in paragraph.runs:
            r.text = ""
        if paragraph.runs:
            paragraph.runs[0].text = new_text
        else:
            paragraph.add_run(new_text)


def _replace_in_cell(cell, mapping: dict[str, str]) -> None:
    for p in cell.paragraphs:
        _replace_in_paragraph(p, mapping)


def entry_to_placeholder_map(entry: Entry) -> dict[str, str]:
    return {
        "entry_id": str(entry.entry_id),
        "column_2": entry.column_2,
        "column_3": entry.column_3,
        "column_4": entry.column_4,
        "column_5": entry.column_5,
        "column_6": entry.column_6,
        "adrese": entry.adrese,
        "objekts": entry.objekts,
        "category": entry.category,
        "datums": entry.column_2,
        "bis_lietas_nr": entry.column_4,
        "client_name": entry.column_6,
    }


def render_docx(template_path: Path, entry: Entry, output_path: Path) -> None:
    mapping = entry_to_placeholder_map(entry)
    doc = Document(str(template_path))

    for p in doc.paragraphs:
        _replace_in_paragraph(p, mapping)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                _replace_in_cell(cell, mapping)

    for section in doc.sections:
        hf = section.header
        for p in hf.paragraphs:
            _replace_in_paragraph(p, mapping)
        for table in hf.tables:
            for row in table.rows:
                for cell in row.cells:
                    _replace_in_cell(cell, mapping)
        ff = section.footer
        for p in ff.paragraphs:
            _replace_in_paragraph(p, mapping)
        for table in ff.tables:
            for row in table.rows:
                for cell in row.cells:
                    _replace_in_cell(cell, mapping)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
