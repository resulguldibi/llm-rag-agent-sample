from __future__ import annotations

from fastapi import FastAPI, HTTPException

from app.config import settings
from app.ingestion import IngestionService
from app.llm_client import OllamaClient
from app.rag_service import RAGService
from app.schemas import AskRequest, AskResponse, IngestRequest, IngestResponse
from app.vector_store import QdrantVectorStore


app = FastAPI(title="Local LLM RAG Agent", version="0.1.0")


def _build_services() -> tuple[IngestionService, RAGService]:
    vector_store = QdrantVectorStore(
        vector_db_path=settings.vector_db_path,
        collection_name=settings.collection_name,
    )
    llm_client = OllamaClient(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        embed_model=settings.ollama_embed_model,
    )
    ingest_service = IngestionService(
        vector_store=vector_store,
        embedding_client=llm_client,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    rag_service = RAGService(vector_store=vector_store, llm_client=llm_client)
    return ingest_service, rag_service


ingestion_service, rag_service = _build_services()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ingest", response_model=IngestResponse)
def ingest(request: IngestRequest) -> IngestResponse:
    try:
        indexed_files, indexed_chunks = ingestion_service.ingest_folder(request.folder_path)
        return IngestResponse(indexed_files=indexed_files, indexed_chunks=indexed_chunks)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ingest hatasi: {exc}") from exc


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    try:
        result = rag_service.ask(question=request.question, top_k=request.top_k)
        return AskResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Soru islenemedi: {exc}") from exc
