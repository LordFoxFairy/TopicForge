import os
from dataclasses import dataclass

from dotenv import load_dotenv


class ConfigurationError(RuntimeError):
    """Raised when required runtime settings are missing."""


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    model: str = "gpt-4.1-mini"
    base_url: str | None = None

    @classmethod
    def from_env(cls, *, load_dotenv_file: bool = True) -> "Settings":
        if load_dotenv_file:
            load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise ConfigurationError("OPENAI_API_KEY is not configured")
        model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip() or "gpt-4.1-mini"
        base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
        return cls(openai_api_key=api_key, model=model, base_url=base_url)
