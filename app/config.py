from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    ollama_base_url: str = "http://localhost:11434"
    default_temperature: float = 0.3
    request_timeout_seconds: float = 120.0
    benchmark_runs: int = 5
    log_failures: bool = True
    failure_log_path: str = "logs/failures.jsonl"

    comparison_models: list[str] = [
        "phi3:latest",
        "llama3.2:latest",
        "qwen2.5:3b"
    ]

    temperature_presets: list[float] = [0.0, 0.3, 0.7, 1.0]
    temperature_experiment_prompt_count: int = 5

    class Config:
        env_prefix = "OLLAMA_BENCH_"


settings = Settings()