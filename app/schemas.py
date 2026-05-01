from typing import List

from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    folder_path: str = Field(..., description="Dokuman klasor yolu")


class IngestResponse(BaseModel):
    indexed_files: int
    indexed_chunks: int


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3)
    top_k: int = Field(default=4, ge=1, le=20)


class SourceChunk(BaseModel):
    source: str
    chunk_index: int
    score: float
    content: str


class AskResponse(BaseModel):
    answer: str
    sources: List[SourceChunk]
