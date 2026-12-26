"""gemini-embedding-2 through Vertex AI or the Gemini API, with an on-disk cache keyed by text hash.

Two facts verified against the live API (2026-12), both of which would silently corrupt an index:
- Sending a *list* of texts in one embed_content call returns ONE combined vector, not one per text.
  So we send one text per request and check the count we get back.
- ``task_type`` (RETRIEVAL_QUERY / RETRIEVAL_DOCUMENT) is accepted but changes nothing for this model.
"""
from __future__ import annotations

import logging
import os
import threading
import time
from pathlib import Path

import numpy as np

from joffrey.kb.chunker import sha256

log = logging.getLogger(__name__)
_RETRY = {429, 500, 502, 503, 504}


class EmbeddingError(RuntimeError):
    pass


def unit(arr: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(arr, axis=-1, keepdims=True)
    n[n == 0] = 1
    return (arr / n).astype(np.float32)


def genai_client():
    """Vertex AI when GOOGLE_CLOUD_PROJECT is set (service account via GOOGLE_APPLICATION_CREDENTIALS),
    otherwise the Gemini API with GOOGLE_API_KEY."""
    from google import genai

    project = os.getenv("GOOGLE_CLOUD_PROJECT")
    if project:
        return genai.Client(vertexai=True, project=project, location=os.getenv("GOOGLE_CLOUD_LOCATION", "global"))
    return genai.Client()


class GeminiEmbedder:
    def __init__(self, model: str = "gemini-embedding-2", dims: int = 768, cache_dir: str | Path = ".cache",
                 client=None):
        self.model, self.dims = model, dims
        self._client = client
        self._path = Path(cache_dir) / f"embeddings-{model}-{dims}.npz"
        self._cache: dict[str, np.ndarray] = {}
        self.calls = 0
        self._lock = threading.Lock()  # the eval runs cases on threads: one client, one cache writer
        if self._path.exists():
            data = np.load(self._path)
            self._cache = dict(zip(data["keys"].tolist(), data["vectors"]))

    def embed(self, texts: list[str]) -> np.ndarray:
        with self._lock:
            return self._embed(texts)

    def _embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dims), dtype=np.float32)
        missing = False
        for i, text in enumerate(texts):
            key = sha256(f"{self.model}|{self.dims}|{text}")
            if key not in self._cache:
                self._cache[key] = self._embed_one(text)
                missing = True
            out[i] = self._cache[key]
        if missing:
            self._save()
        return out

    def _embed_one(self, text: str) -> np.ndarray:
        from google.genai import errors, types

        self._client = self._client or genai_client()
        for attempt in range(5):
            try:
                self.calls += 1
                resp = self._client.models.embed_content(
                    model=self.model, contents=[text],
                    config=types.EmbedContentConfig(output_dimensionality=self.dims))
                vectors = resp.embeddings or []
                if len(vectors) != 1 or len(vectors[0].values or []) != self.dims:
                    raise EmbeddingError(f"expected 1 x {self.dims} vector, got {len(vectors)}")
                return unit(np.asarray(vectors[0].values, dtype=np.float32))
            except errors.APIError as e:
                if e.code not in _RETRY or attempt == 4:
                    raise EmbeddingError(f"{e.code} {e.message}") from e
                time.sleep(0.5 * 2 ** attempt)
        raise EmbeddingError("unreachable")

    def _save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        keys = list(self._cache)
        np.savez(self._path, keys=np.array(keys), vectors=np.stack([self._cache[k] for k in keys]))
