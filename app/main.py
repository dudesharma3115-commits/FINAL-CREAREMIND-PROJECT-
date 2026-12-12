from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import sqlite3

from .database import get_connection, init_db
from .schemas import TemplateCreate, TemplateUpdate, TemplateOut, RenderRequest, RenderResponse
from .rendering import render_template

BASE_DIR = Path(__file__).resolve().parent.parent

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title="Email Template Service API",
    description="Local-only email template management and safe HTML preview service. No email is sent.",
    version="1.0.0",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

def row_to_dict(row):
    return dict(row) if row else None

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard():
    return (BASE_DIR / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/health")
def health():
    return {"status": "ok", "service": "email-template-service", "mode": "local-preview-only"}

@app.post("/api/templates", response_model=TemplateOut, status_code=status.HTTP_201_CREATED)
def create_template(payload: TemplateCreate):
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO templates(name, subject, html_content) VALUES (?, ?, ?)",
            (payload.name.strip(), payload.subject.strip(), payload.html_content),
        )
        row = conn.execute("SELECT * FROM templates WHERE id = ?", (cur.lastrowid,)).fetchone()
        return row_to_dict(row)

@app.get("/api/templates", response_model=list[TemplateOut])
def list_templates(q: str | None = None):
    with get_connection() as conn:
        if q:
            rows = conn.execute(
                "SELECT * FROM templates WHERE name LIKE ? OR subject LIKE ? ORDER BY updated_at DESC, id DESC",
                (f"%{q}%", f"%{q}%"),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM templates ORDER BY updated_at DESC, id DESC").fetchall()
        return [row_to_dict(r) for r in rows]

@app.get("/api/templates/{template_id}", response_model=TemplateOut)
def get_template(template_id: int):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM templates WHERE id = ?", (template_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Template not found")
        return row_to_dict(row)

@app.put("/api/templates/{template_id}", response_model=TemplateOut)
def update_template(template_id: int, payload: TemplateUpdate):
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="Provide at least one field to update")
    if any(value is None for value in updates.values()):
        raise HTTPException(status_code=422, detail="Update fields cannot be null")
    if "name" in updates:
        updates["name"] = updates["name"].strip()
    if "subject" in updates:
        updates["subject"] = updates["subject"].strip()
    updates["updated_at"] = __import__("datetime").datetime.utcnow().isoformat(timespec="seconds")
    columns = ", ".join(f"{key} = ?" for key in updates)
    values = list(updates.values()) + [template_id]
    with get_connection() as conn:
        cur = conn.execute(f"UPDATE templates SET {columns} WHERE id = ?", values)
        if cur.rowcount == 0:
            exists = conn.execute("SELECT id FROM templates WHERE id = ?", (template_id,)).fetchone()
            if not exists:
                raise HTTPException(status_code=404, detail="Template not found")
        row = conn.execute("SELECT * FROM templates WHERE id = ?", (template_id,)).fetchone()
        return row_to_dict(row)

@app.delete("/api/templates/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(template_id: int):
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM templates WHERE id = ?", (template_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Template not found")
    return None

@app.post("/api/templates/{template_id}/preview", response_model=RenderResponse)
def preview_template(template_id: int, payload: RenderRequest):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM templates WHERE id = ?", (template_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Template not found")
    try:
        rendered = render_template(row["html_content"], payload.variables)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"template_id": template_id, "subject": row["subject"], "html": rendered, "preview_only": True}
