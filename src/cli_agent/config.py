import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Load .env automatically if present
load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    """Application configuration container."""

    groq_api_key: Optional[str]
    groq_model: str
    log_level: str
    memory_dir: Path
    notes_file: Path

    def validate_groq(self) -> None:
        """Validate that GROQ_API_KEY is configured.

        Raises:
            ValueError: If GROQ_API_KEY is missing or empty.
        """
        if not self.groq_api_key or not self.groq_api_key.strip():
            raise ValueError(
                "GROQ_API_KEY is not set. Please set it in your environment or .env "
                "file to use AI features."
            )


def get_config(
    project_root: Optional[Path] = None,
    groq_api_key: Optional[str] = None,
    groq_model: Optional[str] = None,
    log_level: Optional[str] = None,
) -> AppConfig:
    """Resolve and return the application configuration.

    Args:
        project_root: Optional root directory override. Defaults to current
            working directory.
        groq_api_key: Optional GROQ_API_KEY override.
        groq_model: Optional model override.
        log_level: Optional log level override.

    Returns:
        AppConfig instance.
    """
    root = project_root if project_root is not None else Path.cwd()
    memory_dir = root / "memory"
    notes_file = memory_dir / "notes.txt"

    resolved_key = (
        groq_api_key if groq_api_key is not None else os.getenv("GROQ_API_KEY")
    )
    resolved_model = (
        groq_model
        if groq_model is not None
        else os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    )
    resolved_log_level = (
        log_level if log_level is not None else os.getenv("LOG_LEVEL", "WARNING")
    )

    return AppConfig(
        groq_api_key=resolved_key,
        groq_model=resolved_model,
        log_level=resolved_log_level,
        memory_dir=memory_dir,
        notes_file=notes_file,
    )
