from pathlib import Path
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openrouter_api_key:str = ""
    openrouter_base_url:str = "https://openrouter.ai/api/v1"

    chat_model: str = "meta-llama/llama-3.1-8b-instruct:free"

    class Config:
        env_file = ".env"

settings = Settings()
