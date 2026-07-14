from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from typing import Iterable

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class SourceChunk:
    source_id: str
    filename: str
    text: str
    score: float = 0.0


def extract_text(filename: str, raw_bytes: bytes) -> str:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        reader = PdfReader(BytesIO(raw_bytes))
        return "\n".join((page.extract_text() or "") for page in reader.pages).strip()
    if lower.endswith((".txt", ".md")):
        return raw_bytes.decode("utf-8", errors="replace").strip()
    raise ValueError(f"Unsupported file type: {filename}")


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 150) -> list[str]:
    clean = " ".join(text.split())
    if not clean:
        return []
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")

    chunks = []
    start = 0
    while start < len(clean):
        end = min(start + chunk_size, len(clean))
        if end < len(clean):
            boundary = clean.rfind(" ", start, end)
            if boundary > start + chunk_size // 2:
                end = boundary
        chunks.append(clean[start:end].strip())
        if end == len(clean):
            break
        start = end - overlap
    return [chunk for chunk in chunks if chunk]


def build_chunks(documents: Iterable[tuple[str, str]]) -> list[SourceChunk]:
    output = []
    counter = 1
    for filename, text in documents:
        for chunk in chunk_text(text):
            output.append(SourceChunk(f"S{counter}", filename, chunk))
            counter += 1
    return output


def retrieve(query: str, chunks: list[SourceChunk], top_k: int = 4) -> list[SourceChunk]:
    if not query.strip() or not chunks:
        return []

    corpus = [chunk.text for chunk in chunks]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(corpus + [query])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
    ranked = scores.argsort()[::-1][:top_k]

    results = []
    for index in ranked:
        if scores[index] <= 0:
            continue
        item = chunks[int(index)]
        results.append(SourceChunk(item.source_id, item.filename, item.text, float(scores[index])))
    return results
