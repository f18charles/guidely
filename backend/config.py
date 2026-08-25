from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openrouter_api_key:str = ""
    openrouter_base_url:str = "https://openrouter.ai/api/v1"

    chat_model: str = "meta-llama/llama-3.1-8b-instruct:free"

    upload_dir: Path = Path("data/uploads")

    #embedding
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384

    #pinecone vector storage
    pinecone_api_key: str = ""
    pinecone_index_name: str = "guidely"
    pinecone_cloud: str = "aws"
    pinecone_region: str = "us-east-1"
    pinecone_namespace: str = "__default__"
    pinecone_embed_model: str = "llama-text-embed-v2"

    chunk_size_tokens: int = 500
    chunk_overlap_tokens: int = 100
    default_top_k: int = 5

    database_url: str = "sqlite:///./guidely.db"

    # auth
    jwt_secret_key: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24  # 24h


    class Config:
        env_file = "../.env"

settings = Settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)