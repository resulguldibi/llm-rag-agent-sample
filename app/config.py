from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    ollama_base_url: str = "http://host.docker.internal:11434"
    ollama_model: str = "llama3.1:8b"
    ollama_embed_model: str = "nomic-embed-text"

    vector_db_path: str = "./vector_db"
    collection_name: str = "rag_documents"

    chunk_size: int = 900
    chunk_overlap: int = 150

    default_top_k: int = 4


settings = Settings()
