"""
Excel import — column numbers are 1-based as in Excel (column 6 = index 5).

Workflow (matches the spec’s “empty columns filled later” idea):
  • Restructuring can leave logical slots empty in a manual layout; in code we never
    read “emptiness” as data.
  • Later stages fill fields from *source* columns:
      – column_2 ← original col 6 (date)
      – column_4 ← original col 14 (BIS)
      – column_5 ← original col 9
      – column_6 ← merge original cols 14 + 15, then clean (SIA, quotes, spaces)
      – adrese, objekts ← split / clean original col 10 (delimiter " · ")
      – category ← original col 7
      – entry_id ← digits after last “/” in original col 3

Uses openpyxl only (no pandas) for broad Python compatibility.
"""
import io
import re
from typing import Any

from openpyxl import load_workbook

DELIM = " · "
SKIP_PREFIXES = (
    "RĪGAS VALSTSPILSĒTAS PAŠVALDĪBAS PILSĒTAS ATTĪSTĪBAS DEPARTAMENTS",
    "Rīgas satiksme TNI",
)
ZALAIS = "(ZAĻAIS KORIDORS)"


def _cell(row: tuple[Any, ...], col_1based: int) -> Any:
    idx = col_1based - 1
    if idx < 0 or idx >= len(row):
        return None
    v = row[idx]
    if v is None:
        return None
    return v


def _str_cell(row: tuple[Any, ...], col_1based: int) -> str:
    v = _cell(row, col_1based)
    if v is None:
        return ""
    return str(v).strip()


def _clean_col6(s: str) -> str:
    s = s.replace("SIA", "")
    s = s.strip().strip('"').strip("'").strip()
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def _remove_zalais(objekts: str) -> str:
    return objekts.replace(ZALAIS, "").strip()


def _parse_entry_id(col3: str) -> int | None:
    if not col3 or "/" not in col3:
        return None
    tail = col3.rsplit("/", 1)[-1].strip()
    nums = re.sub(r"[^\d]", "", tail)
    if not nums:
        return None
    try:
        return int(nums)
    except ValueError:
        return None


def _split_col10(col10: str) -> tuple[str, str]:
    if not col10 or DELIM not in col10:
        return "", _remove_zalais(col10.strip())

    parts = [p.strip() for p in col10.split(DELIM) if p.strip()]
    if not parts:
        return "", ""

    if parts[0] in SKIP_PREFIXES:
        parts = parts[1:]

    if len(parts) >= 3:
        adrese = parts[2]
        objekts = parts[1]
    elif len(parts) == 2:
        adrese = parts[1]
        objekts = parts[0]
    elif len(parts) == 1:
        adrese = ""
        objekts = parts[0]
    else:
        adrese, objekts = "", ""

    return adrese.strip(), _remove_zalais(objekts.strip())


def _merge_14_15(row: tuple[Any, ...]) -> str:
    a = _str_cell(row, 14)
    b = _str_cell(row, 15)
    combined = f"{a} {b}".strip()
    return _clean_col6(combined)


def transform_row(values: tuple[Any, ...]) -> dict[str, Any] | None:
    col3 = _str_cell(values, 3)
    entry_id = _parse_entry_id(col3)
    if entry_id is None:
        return None

    column_2 = _str_cell(values, 6)
    column_4 = _str_cell(values, 14)
    column_5 = _str_cell(values, 9)
    column_6 = _merge_14_15(values)
    category = _str_cell(values, 7)

    adrese, objekts = _split_col10(_str_cell(values, 10))

    return {
        "entry_id": entry_id,
        "column_2": column_2,
        "column_3": col3,
        "column_4": column_4,
        "column_5": column_5,
        "column_6": column_6,
        "adrese": adrese,
        "objekts": objekts,
        "category": category,
    }


REQUIRED_MIN_COLS = 15


def validate_width(n: int) -> list[str]:
    if n < REQUIRED_MIN_COLS:
        return [
            f"Nepieciešamas vismaz {REQUIRED_MIN_COLS} kolonnas, atrasts: {n}.",
        ]
    return []


def process_excel_bytes(content: bytes) -> tuple[list[dict[str, Any]], list[str]]:
    wb = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    ws = wb.active
    if ws is None:
        return [], ["Excel saturā nav aktīvas lapas."]

    out: list[dict[str, Any]] = []
    first = True
    max_seen = 0
    for row in ws.iter_rows(values_only=True):
        if row is None:
            continue
        vals = tuple(row)
        if first:
            errs = validate_width(len(vals))
            if errs:
                wb.close()
                return [], errs
            first = False
            continue
        max_seen = max(max_seen, len(vals))
        if len(vals) < REQUIRED_MIN_COLS:
            padded = vals + (None,) * (REQUIRED_MIN_COLS - len(vals))
        else:
            padded = vals
        rec = transform_row(padded)
        if rec is None:
            continue
        out.append(rec)
    wb.close()
    if first:
        return [], ["Fails ir tukšs."]
    if not out and max_seen == 0:
        return [], ["Nav datu rindu pēc galvenes."]
    return out, []


def objekts_adrese_for_filename(objekts: str) -> str:
    s = objekts
    for w in ("Riga", "Rīga", "riga", "rīga"):
        s = re.sub(rf"\b{re.escape(w)}\b", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def symbol_for_category(category: str) -> str:
    c = category.lower()
    if "tehnisk" in c and "noteikum" in c:
        return "TN"
    if "atzin" in c and ("būv" in c or "buv" in c):
        return "ATZ"
    return "DOC"
