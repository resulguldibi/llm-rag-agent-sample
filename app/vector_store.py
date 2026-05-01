from __future__ import annotations

from typing import Dict, List
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams


class QdrantVectorStore:
    def __init__(self, vector_db_path: str, collection_name: str) -> None:
        self.client = QdrantClient(path=vector_db_path)
        self.collection_name = collection_name
        self._collections_cache: set[str] = set()

    def _collection_exists(self) -> bool:
        if self.collection_name in self._collections_cache:
            return True
        collections = self.client.get_collections().collections
        existing_names = {c.name for c in collections}
        if self.collection_name in existing_names:
            self._collections_cache.add(self.collection_name)
            return True
        return False

    def _ensure_collection(self, vector_size: int) -> None:
        if self._collection_exists():
            return
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )
        self._collections_cache.add(self.collection_name)

    def add_chunks(self, chunks: List[Dict], embeddings: List[List[float]]) -> int:
        if not chunks:
            return 0

        if len(chunks) != len(embeddings):
            raise ValueError("Chunk ve embedding sayisi ayni olmali")

        vector_size = len(embeddings[0])
        if vector_size == 0:
            raise ValueError("Embedding boyutu sifir olamaz")

        self._ensure_collection(vector_size=vector_size)

        points = []
        for chunk, emb in zip(chunks, embeddings):
            points.append(
                PointStruct(
                    id=str(uuid4()),
                    vector=emb,
                    payload={
                        "source": chunk["source"],
                        "chunk_index": chunk["chunk_index"],
                        "content": chunk["content"],
                    },
                )
            )

        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
            wait=True,
        )
        return len(chunks)

    def search(self, query_vector: List[float], top_k: int) -> List[Dict]:
        if not self._collection_exists():
            return []

        hits = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=top_k,
            with_payload=True,
        )

        response = []
        for hit in hits:
            payload = hit.payload or {}
            response.append(
                {
                    "content": payload.get("content", ""),
                    "source": payload.get("source", "unknown"),
                    "chunk_index": int(payload.get("chunk_index", -1)),
                    "score": float(hit.score),
                }
            )

        return response
