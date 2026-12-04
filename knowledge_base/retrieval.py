"""Dependency-light BM25 retrieval over explicitly configured text documents."""

from __future__ import annotations

import math
import os
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

_TOKEN_PATTERN = re.compile(r"[a-z0-9]+", re.IGNORECASE)
_SUPPORTED_SUFFIXES = {".md", ".txt"}
_MAX_DOCUMENT_BYTES = 1_000_000
_DEFAULT_CHUNK_WORDS = 180
_DEFAULT_OVERLAP_WORDS = 30


@dataclass(frozen=True)
class RetrievedChunk:
    """A matching text excerpt and its source-relative path."""

    source: str
    text: str
    score: float


@dataclass(frozen=True)
class _IndexedChunk:
    source: str
    text: str
    tokens: tuple[str, ...]
    frequencies: Counter[str]


class LocalKnowledgeBase:
    """Read-only lexical retrieval over approved Markdown and plain-text files."""

    def __init__(self, chunks: Iterable[tuple[str, str]]) -> None:
        self._chunks = tuple(
            _IndexedChunk(
                source=source,
                text=text,
                tokens=tuple(_TOKEN_PATTERN.findall(text.lower())),
                frequencies=Counter(_TOKEN_PATTERN.findall(text.lower())),
            )
            for source, text in chunks
            if text.strip()
        )

    @classmethod
    def from_sources(
        cls,
        sources: Iterable[tuple[str, str]],
        *,
        chunk_words: int = _DEFAULT_CHUNK_WORDS,
        overlap_words: int = _DEFAULT_OVERLAP_WORDS,
    ) -> LocalKnowledgeBase:
        """Build a BM25 index from in-memory ``(source, text)`` pairs."""

        if chunk_words <= 0 or overlap_words < 0 or overlap_words >= chunk_words:
            raise ValueError("Chunk size must be positive and overlap smaller than chunk size")
        documents: list[tuple[str, str]] = []
        for source, text in sources:
            if not text or not text.strip():
                continue
            documents.extend(
                (source, chunk)
                for chunk in _split_into_chunks(text, chunk_words, overlap_words)
            )
        return cls(documents)

    @classmethod
    def from_environment(cls) -> LocalKnowledgeBase | None:
        """Load only from an explicitly configured approved-document directory."""

        configured_directory = os.getenv("CARE_PLUS_KB_DIRECTORY", "").strip()
        if not configured_directory:
            return None
        return cls.from_directory(Path(configured_directory))

    @classmethod
    def from_directory(
        cls,
        directory: Path,
        *,
        chunk_words: int = _DEFAULT_CHUNK_WORDS,
        overlap_words: int = _DEFAULT_OVERLAP_WORDS,
    ) -> LocalKnowledgeBase:
        root = directory.expanduser().resolve(strict=True)
        if not root.is_dir():
            raise ValueError("Knowledge-base path must be a directory")
        if chunk_words <= 0 or overlap_words < 0 or overlap_words >= chunk_words:
            raise ValueError("Chunk size must be positive and overlap smaller than chunk size")

        documents: list[tuple[str, str]] = []
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise ValueError("Knowledge-base directories cannot contain symbolic links")
            if not path.is_file() or path.suffix.lower() not in _SUPPORTED_SUFFIXES:
                continue
            resolved_path = path.resolve(strict=True)
            if root not in resolved_path.parents:
                raise ValueError("Knowledge-base document resolves outside its configured directory")
            if path.stat().st_size > _MAX_DOCUMENT_BYTES:
                raise ValueError(f"Knowledge-base document exceeds {_MAX_DOCUMENT_BYTES} bytes")
            text = path.read_text(encoding="utf-8")
            relative_source = path.relative_to(root).as_posix()
            documents.extend(
                (relative_source, chunk)
                for chunk in _split_into_chunks(text, chunk_words, overlap_words)
            )
        return cls(documents)

    def search(self, query: str, *, limit: int = 3) -> list[RetrievedChunk]:
        """Return the highest BM25-scoring excerpts, or an empty list if unmatched."""

        if limit <= 0:
            raise ValueError("Search limit must be positive")
        query_terms = _TOKEN_PATTERN.findall(query.lower())
        if not query_terms or not self._chunks:
            return []

        document_count = len(self._chunks)
        average_length = sum(len(chunk.tokens) for chunk in self._chunks) / document_count
        if average_length == 0:
            return []

        document_frequency = Counter(
            term
            for chunk in self._chunks
            for term in chunk.frequencies
        )
        unique_query_terms = set(query_terms)
        scored: list[RetrievedChunk] = []
        for chunk in self._chunks:
            score = 0.0
            length_ratio = len(chunk.tokens) / average_length
            for term in unique_query_terms:
                frequency = chunk.frequencies.get(term, 0)
                if frequency == 0:
                    continue
                frequency_in_documents = document_frequency[term]
                inverse_frequency = math.log(
                    1 + (document_count - frequency_in_documents + 0.5)
                    / (frequency_in_documents + 0.5)
                )
                score += inverse_frequency * (
                    frequency * 2.5
                    / (frequency + 1.5 * (1 - 0.75 + 0.75 * length_ratio))
                )
            if score > 0:
                scored.append(RetrievedChunk(chunk.source, chunk.text, score))

        return sorted(scored, key=lambda item: item.score, reverse=True)[:limit]


def _split_into_chunks(text: str, chunk_words: int, overlap_words: int) -> list[str]:
    words = text.split()
    if not words:
        return []
    step = chunk_words - overlap_words
    return [
        " ".join(words[start : start + chunk_words])
        for start in range(0, len(words), step)
        if words[start : start + chunk_words]
    ]
