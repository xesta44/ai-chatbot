from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from dataclasses import dataclass


@dataclass
class RetrievalResult:
    entry_id: int
    title: str
    content: str
    category: str
    score: float
    chunk: str


class TFIDFRetriever:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            max_features=5000,
            sublinear_tf=True,
        )
        self._entries = []
        self._chunks = []
        self._chunk_to_entry = []
        self._matrix = None
        self._dirty = True

    def index(self, entries: list) -> None:
        """Build TF-IDF index from knowledge entries."""
        self._entries = entries
        self._chunks = []
        self._chunk_to_entry = []

        for entry in entries:
            # index title + content as one chunk (good enough for FAQ-style KB)
            combined = f"{entry.title}. {entry.content}"
            self._chunks.append(combined)
            self._chunk_to_entry.append(entry)

        if self._chunks:
            self._matrix = self.vectorizer.fit_transform(self._chunks)
        else:
            self._matrix = None
        self._dirty = False

    def search(self, query: str, top_k: int = 3, threshold: float = 0.05) -> list[RetrievalResult]:
        """Return top-k relevant chunks above threshold."""
        if self._matrix is None or len(self._chunks) == 0:
            return []

        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self._matrix).flatten()
        top_indices = np.argsort(scores)[::-1][:top_k]

        results = []
        for idx in top_indices:
            score = float(scores[idx])
            if score < threshold:
                break
            entry = self._chunk_to_entry[idx]
            results.append(RetrievalResult(
                entry_id=entry.id,
                title=entry.title,
                content=entry.content,
                category=entry.category,
                score=score,
                chunk=self._chunks[idx],
            ))
        return results

    def needs_reindex(self) -> bool:
        return self._dirty

    def mark_dirty(self) -> None:
        self._dirty = True


# Singleton retriever instance
retriever = TFIDFRetriever()
