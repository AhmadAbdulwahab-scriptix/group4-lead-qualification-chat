"""Environment-based configuration for the backend-only llama.cpp MVP."""
from functools import lru_cache
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    llm_backend: Literal["llama_cpp", "stub"] = "stub"
    hf_gguf_repo_id: str = "unsloth/Phi-4-mini-instruct-GGUF"
    hf_gguf_filename: str = "Phi-4-mini-instruct-Q4_K_M.gguf"
    model_path: str = ""
    llm_temperature: float = 0.2
    llm_max_reply_tokens: int = 220
    llm_context_window_tokens: int = 4096
    llm_cpu_threads: int = 4
    database_path: str = "data/leads.db"
    business_name: str = "Acme Software"
    business_offer: str = "Custom web and mobile software development"
    chat_max_message_chars: int = 1000
    chat_history_max_messages: int = 20
    chat_history_max_chars: int = 8000
    chat_max_user_messages: int = 12
    lead_qualified_min_score: int = 6


@lru_cache
def get_settings() -> Settings:
    return Settings()
