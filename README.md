# Excel → Word

## What this app does (simple)

1. You upload an **Excel** file. The program reads each **data row** (not the header row).
2. For each row it **copies and transforms** values from fixed column positions (see below). Nothing is sent to Word yet.
3. Each finished row is saved in a **database** as one **record**.
4. You pick a **Word template** (with placeholders like `{{ objekts }}`) and a record. The app creates a **new Word file** and fills the placeholders.
5. **Statistics** count how many records you have and how many Word files you have generated.

---

## Deleting a record (soft delete)

When the app asks whether to delete a record after you download the Word file:

- **Soft delete** means the record is **not erased from the disk forever**. It is marked as **deleted** and **hidden** from normal lists, so you do not use it again by mistake.
- **Export history** (logs of generated files) can stay meaningful because the database is not torn apart by hard deletes.

So “delete” here = **hide / mark deleted**, not “wipe all trace from the database.”

---

## Categories, TN / ATZ, and statistics (simple)

- In your Excel, **column 7** is read as the **category** text for that row (for example: technical rules vs. opinions). It is stored as plain text.
- **Filename prefix**: when building the output file name, the app guesses a short code from that text:
  - If the text looks like **technical rules** (“tehnisk…” + “noteikum…”) → prefix **TN**.
  - If it looks like **opinions about building readiness** (“atzin…” and “būv…”) → prefix **ATZ**.
  - Otherwise → **DOC**.
- **Statistics** group similar wording into broad buckets (for example “Atzinumi” vs “Tehnisko noteikumu pieprasījumi”) so charts and tables stay readable even if the exact wording in Excel varies slightly.

You do **not** need to type special codes in Excel—only the usual category text in column 7.

---

## Empty columns and “later stages” (how import works)

In the **full Excel workflow**, the sheet is reorganised step by step:

1. Some cells are **moved** to new positions. After that, certain positions can be **empty** on purpose—they are placeholders in the layout.
2. **Later steps** fill those positions **from other columns**:
   - **Merge step**: values from **columns 14 and 15** are combined, cleaned (e.g. remove “SIA”, trim quotes), and stored as **`column_6`** in the database—not read from an empty cell.
   - **Text step**: **column 10** is split by the delimiter ` · `; the result fills **`adrese`** and **`objekts`**—again not from blank cells.

So: **empty slots in the middle of the layout are filled when those later rules run.**  
This program applies the same rules **in one pass** when importing: it reads the **original** columns (3, 6, 7, 9, 10, 14, 15, …) and writes the **final** fields (`column_2` … `column_6`, `adrese`, `objekts`, …). You should **not** expect data to appear in “empty” Excel cells first; the data enters those logical fields **at the merge/text stage** of the workflow.

---

## Practical notes

- The **first row** of the sheet is the **header** and is **not** imported as data.
- **SQLite** database, templates, and generated Word files live under `backend/data/` by default.

## Backend (FastAPI)

```text
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API base: `http://127.0.0.1:8000/api`. Data: `backend/data/` (SQLite, templates, generated files).

On first start, a sample template `data/templates/piemers.docx` is created if missing.

## Frontend (Vue 3 + Vite)

Requires [Node.js](https://nodejs.org/) (npm on PATH).

```text
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` (Vite proxies `/api` to port 8000).

## Template placeholders

Use `{{ field_name }}` in Word, e.g. `{{ objekts }}`, `{{ adrese }}`, `{{ column_2 }}` … `{{ column_6 }}`, `{{ category }}`, `{{ entry_id }}`, aliases `{{ datums }}`, `{{ bis_lietas_nr }}`, `{{ client_name }}`.
