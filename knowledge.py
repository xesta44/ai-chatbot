from sqlalchemy.orm import Session
from database import KnowledgeEntry
from datetime import datetime, timezone
import re


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into overlapping chunks."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    chunks = []
    current = []
    current_len = 0

    for sentence in sentences:
        sentence_len = len(sentence)
        if current_len + sentence_len > chunk_size and current:
            chunks.append(" ".join(current))
            # keep last sentence for overlap
            current = current[-1:] if overlap > 0 else []
            current_len = len(current[0]) if current else 0
        current.append(sentence)
        current_len += sentence_len

    if current:
        chunks.append(" ".join(current))

    return chunks if chunks else [text]


def create_entry(db: Session, title: str, content: str, category: str = "general") -> KnowledgeEntry:
    entry = KnowledgeEntry(title=title, content=content, category=category)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def get_all_entries(db: Session) -> list[KnowledgeEntry]:
    return db.query(KnowledgeEntry).order_by(KnowledgeEntry.updated_at.desc()).all()


def get_entry(db: Session, entry_id: int) -> KnowledgeEntry | None:
    return db.query(KnowledgeEntry).filter(KnowledgeEntry.id == entry_id).first()


def update_entry(db: Session, entry_id: int, title: str, content: str, category: str) -> KnowledgeEntry | None:
    entry = get_entry(db, entry_id)
    if entry:
        entry.title = title
        entry.content = content
        entry.category = category
        entry.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(entry)
    return entry


def delete_entry(db: Session, entry_id: int) -> bool:
    entry = get_entry(db, entry_id)
    if entry:
        db.delete(entry)
        db.commit()
        return True
    return False


def count_entries(db: Session) -> int:
    return db.query(KnowledgeEntry).count()
