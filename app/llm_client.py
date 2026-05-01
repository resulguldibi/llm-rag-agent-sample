from __future__ import annotations

import requests


class OllamaClient:
    def __init__(self, base_url: str, model: str, embed_model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.embed_model = embed_model

    def generate(self, prompt: str, temperature: float = 0.2) -> str:
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature},
        }

        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()

        data = response.json()
        return data.get("response", "").strip()

    def _embed_single(self, text: str) -> list[float]:
        old_url = f"{self.base_url}/api/embeddings"
        old_payload = {"model": self.embed_model, "prompt": text}
        old_response = requests.post(old_url, json=old_payload, timeout=120)
        if old_response.ok:
            old_data = old_response.json()
            vector = old_data.get("embedding")
            if isinstance(vector, list) and vector:
                return vector

        new_url = f"{self.base_url}/api/embed"
        new_payload = {"model": self.embed_model, "input": [text]}
        new_response = requests.post(new_url, json=new_payload, timeout=120)
        new_response.raise_for_status()
        new_data = new_response.json()
        vectors = new_data.get("embeddings", [])
        if not vectors:
            raise ValueError("Ollama embedding cevabi bos dondu")
        return vectors[0]

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for text in texts:
            vectors.append(self._embed_single(text))
        return vectors
