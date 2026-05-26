import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ollama_host: str = "http://localhost:11434"
    llm_model: str = "qwen2.5:14b"
    llm_temperature: float = 0.3
    max_search_results: int = 5
    max_sub_questions: int = 5
    max_research_loops: int = 2
    chunk_size: int = 1000
    chunk_overlap: int = 100

    class Config:
        env_file = ".env"


settings = Settings()

os.environ.setdefault("USER_AGENT", "AIResearchAssist/1.0")
