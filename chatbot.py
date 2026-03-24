from retriever import RetrievalResult
import re


def _confidence_label(score: float) -> str:
    if score >= 0.4:
        return "High"
    elif score >= 0.15:
        return "Medium"
    else:
        return "Low"


def _truncate(text: str, max_len: int = 300) -> str:
    if len(text) <= max_len:
        return text
    return text[:max_len].rsplit(" ", 1)[0] + "…"


def generate_answer(query: str, results: list[RetrievalResult]) -> dict:
    """
    Template-based RAG answer generation.
    Returns: {answer, confidence, sources, confidence_label}
    """
    if not results:
        return {
            "answer": (
                "I wasn't able to find relevant information in the knowledge base for your question. "
                "Please try rephrasing, or contact support for further assistance."
            ),
            "confidence": 0.0,
            "confidence_label": "None",
            "sources": [],
        }

    top = results[0]
    confidence = top.score
    confidence_label = _confidence_label(confidence)

    # Build answer from top result
    excerpt = _truncate(top.content, 350)

    # Vary intro phrasing
    intros = [
        f"Based on our knowledge base, here's what I found about **{top.title}**:",
        f"Here's the relevant information from **{top.title}**:",
        f"According to our records on **{top.title}**:",
    ]
    import hashlib
    idx = int(hashlib.md5(query.encode()).hexdigest(), 16) % len(intros)
    intro = intros[idx]

    answer_parts = [intro, "", excerpt]

    # Add supplementary info from second result if confidence is decent
    if len(results) > 1 and results[1].score > 0.1:
        second = results[1]
        answer_parts.append(
            f"\n\nAdditionally, from **{second.title}**: {_truncate(second.content, 200)}"
        )

    answer = "\n".join(answer_parts)

    sources = [
        {
            "id": r.entry_id,
            "title": r.title,
            "category": r.category,
            "score": round(r.score, 4),
        }
        for r in results
    ]

    return {
        "answer": answer,
        "confidence": round(confidence, 4),
        "confidence_label": confidence_label,
        "sources": sources,
    }
