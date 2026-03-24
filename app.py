from fastapi import FastAPI, Request, Depends, HTTPException, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import time

from database import get_db, init_db
from knowledge import create_entry, get_all_entries, get_entry, delete_entry, count_entries
from retriever import retriever
from chatbot import generate_answer
from seed_data import seed

app = FastAPI(title="AskBase — AI Knowledge Base Chatbot")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# ─── Startup ───────────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup():
    init_db()
    seed()
    # Build initial index
    from database import SessionLocal
    db = SessionLocal()
    try:
        entries = get_all_entries(db)
        retriever.index(entries)
    finally:
        db.close()


def ensure_index(db: Session):
    """Re-index if dirty."""
    if retriever.needs_reindex():
        entries = get_all_entries(db)
        retriever.index(entries)


# ─── Pages ─────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def chat_page(request: Request):
    return templates.TemplateResponse("chat.html", {"request": request})


@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request, db: Session = Depends(get_db)):
    entries = get_all_entries(db)
    categories = sorted(set(e.category for e in entries))
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "entries": entries,
        "categories": categories,
        "total_entries": len(entries),
    })


# ─── API: Chat ─────────────────────────────────────────────────────────────────

class AskRequest(BaseModel):
    query: str
    top_k: Optional[int] = 3


@app.post("/api/ask")
async def ask(body: AskRequest, db: Session = Depends(get_db)):
    query = body.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    ensure_index(db)
    start = time.time()
    results = retriever.search(query, top_k=body.top_k)
    elapsed = round((time.time() - start) * 1000, 1)

    answer_data = generate_answer(query, results)

    # Log query
    from database import SessionLocal, QueryLog
    log_db = SessionLocal()
    try:
        log = QueryLog(
            query=query,
            answer=answer_data["answer"],
            confidence=answer_data["confidence"],
            matched_entry_id=results[0].entry_id if results else None,
        )
        log_db.add(log)
        log_db.commit()
    finally:
        log_db.close()

    return {
        **answer_data,
        "query": query,
        "search_time_ms": elapsed,
        "results_found": len(results),
    }


# ─── API: Knowledge Base ────────────────────────────────────────────────────────

@app.get("/api/knowledge")
async def list_knowledge(db: Session = Depends(get_db)):
    entries = get_all_entries(db)
    return [
        {
            "id": e.id,
            "title": e.title,
            "category": e.category,
            "content_preview": e.content[:150] + "…" if len(e.content) > 150 else e.content,
            "created_at": e.created_at.isoformat(),
            "updated_at": e.updated_at.isoformat(),
        }
        for e in entries
    ]


class KnowledgeCreate(BaseModel):
    title: str
    content: str
    category: Optional[str] = "general"


@app.post("/api/knowledge", status_code=201)
async def add_knowledge(body: KnowledgeCreate, db: Session = Depends(get_db)):
    if not body.title.strip() or not body.content.strip():
        raise HTTPException(status_code=400, detail="Title and content are required")
    entry = create_entry(db, title=body.title.strip(), content=body.content.strip(), category=body.category.strip())
    retriever.mark_dirty()
    return {"id": entry.id, "title": entry.title, "category": entry.category}


@app.delete("/api/knowledge/{entry_id}")
async def remove_knowledge(entry_id: int, db: Session = Depends(get_db)):
    if not delete_entry(db, entry_id):
        raise HTTPException(status_code=404, detail="Entry not found")
    retriever.mark_dirty()
    return {"deleted": True}


# ─── API: Analytics ────────────────────────────────────────────────────────────

@app.get("/api/analytics")
async def analytics(db: Session = Depends(get_db)):
    from database import QueryLog
    from sqlalchemy import func

    total_queries = db.query(QueryLog).count()
    avg_confidence = db.query(func.avg(QueryLog.confidence)).scalar() or 0.0
    no_match = db.query(QueryLog).filter(QueryLog.confidence < 0.05).count()

    recent = (
        db.query(QueryLog)
        .order_by(QueryLog.created_at.desc())
        .limit(10)
        .all()
    )

    # Top queries (simple: group by exact query text)
    top_queries_raw = (
        db.query(QueryLog.query, func.count(QueryLog.query).label("cnt"))
        .group_by(QueryLog.query)
        .order_by(func.count(QueryLog.query).desc())
        .limit(5)
        .all()
    )

    return {
        "total_queries": total_queries,
        "avg_confidence": round(float(avg_confidence), 4),
        "no_match_rate": round(no_match / total_queries, 4) if total_queries else 0.0,
        "kb_entries": count_entries(db),
        "top_queries": [{"query": q, "count": c} for q, c in top_queries_raw],
        "recent_queries": [
            {
                "query": q.query,
                "confidence": q.confidence,
                "created_at": q.created_at.isoformat(),
            }
            for q in recent
        ],
    }


# ─── Admin form endpoints ───────────────────────────────────────────────────────

@app.post("/admin/add")
async def admin_add(
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
    category: str = Form("general"),
    db: Session = Depends(get_db),
):
    if title.strip() and content.strip():
        create_entry(db, title=title.strip(), content=content.strip(), category=category.strip())
        retriever.mark_dirty()
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/admin", status_code=303)


@app.post("/admin/delete/{entry_id}")
async def admin_delete(entry_id: int, db: Session = Depends(get_db)):
    delete_entry(db, entry_id)
    retriever.mark_dirty()
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/admin", status_code=303)
