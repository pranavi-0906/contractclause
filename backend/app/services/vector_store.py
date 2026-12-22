import os
import re
from typing import List, Dict, Any

import numpy as np


class LocalVectorStore:
    def __init__(self, dimensions: int = 128):
        self.dimensions = dimensions
        self.records: List[Dict[str, Any]] = []

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r"[a-zA-Z0-9]+", text.lower())

    def _embed_text(self, text: str) -> np.ndarray:
        tokens = self._tokenize(text)
        vector = np.zeros(self.dimensions, dtype=float)

        for idx, token in enumerate(tokens):
            if not token:
                continue
            hash_value = abs(hash(token)) % self.dimensions
            vector[hash_value] += 1.0

        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        return vector

    def add(self, chunk_text: str, metadata: Dict[str, Any]) -> None:
        self.records.append({
            "text": chunk_text,
            "vector": self._embed_text(chunk_text),
            "metadata": metadata,
        })

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        if not self.records:
            return []

        query_vector = self._embed_text(query)
        scores = []

        for record in self.records:
            vector = record["vector"]
            similarity = float(np.dot(vector, query_vector))
            scores.append({"score": similarity, **record})

        scored = sorted(scores, key=lambda item: item["score"], reverse=True)
        return scored[:top_k]
