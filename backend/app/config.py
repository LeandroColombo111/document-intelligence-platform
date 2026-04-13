from functools import lru_cache

from pydantic import Field, ValidationError, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    postgres_user: str = Field(..., alias="POSTGRES_USER")
    postgres_password: str = Field(..., alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(..., alias="POSTGRES_DB")
    postgres_host: str = Field(..., alias="POSTGRES_HOST")
    postgres_port: int = Field(..., alias="POSTGRES_PORT")
    qdrant_url: str = Field(..., alias="QDRANT_URL")
    ollama_url: str = Field(..., alias="OLLAMA_URL")
    ollama_llm_model: str = Field(..., alias="OLLAMA_LLM_MODEL")
    ollama_embed_model: str = Field(..., alias="OLLAMA_EMBED_MODEL")
    upload_dir: str = "data/uploads"
    bm25_index_path: str = "data/bm25/bm25_index.pkl"
    qdrant_collection: str = "documents"

    @computed_field
    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @computed_field
    @property
    def postgres_hostport(self) -> str:
        return f"{self.postgres_host}:{self.postgres_port}"


@lru_cache
def get_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as exc:
        missing = [
            ".".join(str(part) for part in error["loc"])
            for error in exc.errors()
            if error["type"] == "missing"
        ]
        if missing:
            raise RuntimeError(
                "Faltan variables de entorno obligatorias: "
                + ", ".join(missing)
                + ". Copiá .env.example a .env y completá los valores."
            ) from exc
        raise RuntimeError(f"Configuración inválida: {exc}") from exc
