from __future__ import annotations

from typing import Dict, List

from app.llm_client import OllamaClient
from app.vector_store import QdrantVectorStore


class RAGService:
    def __init__(self, vector_store: QdrantVectorStore, llm_client: OllamaClient) -> None:
        self.vector_store = vector_store
        self.llm_client = llm_client

    def _build_prompt(self, question: str, contexts: List[Dict]) -> str:
        context_lines = []
        for i, ctx in enumerate(contexts, start=1):
            context_lines.append(
                f"[{i}] source={ctx['source']} chunk={ctx['chunk_index']}\n{ctx['content']}"
            )
        context_text = "\n\n".join(context_lines)

        return (
            "Asagidaki baglamlari kullanarak soruyu yanitla. "
            "Baglamda olmayan bir bilgi icin uydurma yapma; yeterli bilgi yoksa bunu net soyle.\n\n"
            f"Soru:\n{question}\n\n"
            f"Baglam:\n{context_text}\n\n"
            "Yaniti Turkce ver."
        )

    def ask(self, question: str, top_k: int) -> Dict:
        query_vector = self.llm_client.embed_texts([question])[0]
        contexts = self.vector_store.search(query_vector=query_vector, top_k=top_k)

        if not contexts:
            return {
                "answer": "Ilgili dokuman bulunamadi.",
                "sources": [],
            }

        prompt = self._build_prompt(question=question, contexts=contexts)
        answer = self.llm_client.generate(prompt=prompt)

        return {
            "answer": answer,
            "sources": contexts,
        }
