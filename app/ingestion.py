from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

from docx import Document
from pypdf import PdfReader

from app.llm_client import OllamaClient
from app.vector_store import QdrantVectorStore


SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


def _read_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = [(page.extract_text() or "") for page in reader.pages]
    return "\n".join(pages).strip()


def _read_docx(path: Path) -> str:
    doc = Document(str(path))
    parts = [p.text for p in doc.paragraphs if p.text and p.text.strip()]
    return "\n".join(parts).strip()


def _read_file(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        return _read_pdf(path)
    if path.suffix.lower() == ".docx":
        return _read_docx(path)
    return ""


def _chunk_text(text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
    clean = " ".join(text.split())
    if not clean:
        return []

    chunks: List[str] = []
    start = 0
    step = max(chunk_size - chunk_overlap, 1)

    while start < len(clean):
        end = min(start + chunk_size, len(clean))
        chunk = clean[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += step

    return chunks


class IngestionService:
    def __init__(
        self,
        vector_store: QdrantVectorStore,
        embedding_client: OllamaClient,
        chunk_size: int,
        chunk_overlap: int,
    ) -> None:
        self.vector_store = vector_store
        self.embedding_client = embedding_client
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def ingest_folder(self, folder_path: str) -> Tuple[int, int]:
        base = Path(folder_path)
        if not base.exists() or not base.is_dir():
            raise FileNotFoundError(f"Klasor bulunamadi: {folder_path}")

        files = [
            p
            for p in base.rglob("*")
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
        ]

        all_chunks: List[Dict] = []
        indexed_files = 0

        for file_path in files:
            content = _read_file(file_path)
            if not content:
                continue

            chunked = _chunk_text(
                text=content,
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap,
            )
            if not chunked:
                continue

            indexed_files += 1
            for idx, chunk in enumerate(chunked):
                all_chunks.append(
                    {
                        "source": str(file_path),
                        "chunk_index": idx,
                        "content": chunk,
                    }
                )

        if not all_chunks:
            return indexed_files, 0

        chunk_texts = [chunk["content"] for chunk in all_chunks]
        embeddings = self.embedding_client.embed_texts(chunk_texts)
        indexed_chunks = self.vector_store.add_chunks(all_chunks, embeddings)
        return indexed_files, indexed_chunks
