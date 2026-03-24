# AskBase — AI Knowledge Base Chatbot

A production-quality RAG-style chatbot that answers questions from a custom knowledge base using TF-IDF semantic search. No GPU, no external API keys — just Python.

![AskBase Demo](https://img.shields.io/badge/demo-live-brightgreen) ![Python](https://img.shields.io/badge/python-3.12-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688) ![License](https://img.shields.io/badge/license-MIT-lightgrey)

---

## Features

| Feature | Details |
|---------|---------|
| 🔍 **Semantic Search** | TF-IDF with bigrams + cosine similarity via scikit-learn |
| 💬 **Chat Interface** | Real-time async chat, typing indicator, confidence badges |
| 📚 **Knowledge Base** | Pre-seeded with 21 TechCorp Solutions FAQ entries |
| 🛠️ **Admin Panel** | Add/delete entries, view analytics, category filters |
| 📊 **Analytics** | Query logs, confidence scores, no-match rate |
| 🔌 **REST API** | `/api/ask`, `/api/knowledge`, `/api/analytics` with OpenAPI docs |
| 🗄️ **SQLite** | Zero-config persistent storage via SQLAlchemy |

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Start the server (seeds DB automatically on first run)
uvicorn app:app --reload --port 8000
```

Open:
- **Chat**: http://localhost:8000
- **Admin Panel**: http://localhost:8000/admin
- **API Docs**: http://localhost:8000/docs

---

## Architecture

```
User Query
    │
    ▼
TF-IDF Retriever (scikit-learn)
    │  Vectorizes query + KB entries
    │  Cosine similarity ranking
    │
    ▼
Top-K Results (threshold filtered)
    │
    ▼
Answer Generator (chatbot.py)
    │  Template-based RAG response
    │  Cites source entries
    │  Returns confidence score
    │
    ▼
JSON Response → Chat UI
```

### Tech Stack

- **Backend**: Python 3.12, FastAPI, Uvicorn
- **ORM**: SQLAlchemy 2.0 + SQLite
- **Retrieval**: scikit-learn `TfidfVectorizer` + `cosine_similarity`
- **Templates**: Jinja2
- **Frontend**: TailwindCSS CDN + Vanilla JS (no framework)

---

## API Reference

### `POST /api/ask`
Ask a question against the knowledge base.

```json
// Request
{ "query": "What is the refund policy?", "top_k": 3 }

// Response
{
  "answer": "Based on our knowledge base, here's what I found about **Refund Policy**:\n...",
  "confidence": 0.4821,
  "confidence_label": "High",
  "sources": [{"id": 4, "title": "Refund Policy", "category": "billing", "score": 0.4821}],
  "query": "What is the refund policy?",
  "search_time_ms": 2.3,
  "results_found": 2
}
```

### `GET /api/knowledge`
List all knowledge base entries.

### `POST /api/knowledge`
Add a new entry.
```json
{ "title": "New FAQ", "content": "...", "category": "support" }
```

### `DELETE /api/knowledge/{id}`
Remove an entry.

### `GET /api/analytics`
Query statistics and top queries.

---

## Knowledge Base

Pre-seeded with **21 TechCorp Solutions** FAQ entries across 6 categories:

| Category | Entries |
|----------|---------|
| pricing | Pricing plans, free trial, annual discounts, white label |
| billing | Refund policy, payment methods, cancellation |
| product | Core features, automation, analytics, team mgmt, mobile |
| support | Support hours, customer success |
| integrations | Integrations list, API access |
| security | SOC 2, encryption, backups, uptime SLA |

---

## Project Structure

```
ai-chatbot/
├── app.py          — FastAPI app, routes, startup
├── knowledge.py    — CRUD operations for KB entries
├── retriever.py    — TF-IDF indexing + search
├── chatbot.py      — Answer generation from retrieved chunks
├── database.py     — SQLAlchemy models + session
├── seed_data.py    — 21 TechCorp FAQ entries
├── templates/
│   ├── base.html   — Nav + layout
│   ├── chat.html   — Chat UI with async JS
│   └── admin.html  — Admin panel + analytics
├── static/
│   └── style.css   — Custom animations
└── requirements.txt
```

---

## How RAG Works Here

1. **Indexing**: At startup, all KB entries are vectorized with `TfidfVectorizer(ngram_range=(1,2))`
2. **Query**: User question is vectorized with the same vocabulary
3. **Retrieval**: Cosine similarity finds top-K most relevant entries
4. **Threshold**: Results below 0.05 similarity are discarded ("I don't know")
5. **Generation**: Template-based response quotes the top entry with citation
6. **Logging**: Every query is logged with confidence score for analytics

---

## License

MIT — demo project, TechCorp Solutions is fictional.
