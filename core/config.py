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
    langsmith_api_key: str = ""
    langsmith_tracing_v2: bool = False
    langsmith_project: str = "research-assist"

    class Config:
        env_file = ".env"


settings = Settings()

os.environ.setdefault("USER_AGENT", "AIResearchAssist/1.0")

if settings.langsmith_api_key:
    os.environ["LANGSMITH_API_KEY"] = settings.langsmith_api_key
    os.environ["LANGSMITH_TRACING_V2"] = str(settings.langsmith_tracing_v2).lower()
    os.environ["LANGSMITH_PROJECT"] = settings.langsmith_project
