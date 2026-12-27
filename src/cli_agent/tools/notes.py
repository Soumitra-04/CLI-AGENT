import datetime
from pathlib import Path
from typing import Optional

from cli_agent.config import get_config
from cli_agent.utils.logging import get_logger

logger = get_logger("notes")


def save_note(text: str, notes_file: Optional[Path] = None) -> str:
    """Save a timestamped note to the configured notes file.

    Args:
        text: The content of the note. Must not be empty.
        notes_file: Optional custom Path to save note. Defaults to config notes_file.

    Returns:
        A confirmation message string on success.

    Raises:
        ValueError: If text is empty or only whitespace.
        OSError: If writing to the file fails due to filesystem permissions or errors.
    """
    cleaned_text = text.strip() if text else ""
    if not cleaned_text:
        raise ValueError("Note content cannot be empty.")

    target_file = notes_file if notes_file is not None else get_config().notes_file

    try:
        # Ensure parent directory exists
        target_file.parent.mkdir(parents=True, exist_ok=True)

        now = datetime.datetime.now()
        timestamp = now.strftime("%Y-%m-%d %H:%M")
        formatted_entry = f"[{timestamp}] {cleaned_text}\n"

        with open(target_file, "a", encoding="utf-8") as f:
            f.write(formatted_entry)

        logger.info(f"Note saved to {target_file}")
        return f"Note saved successfully at [{timestamp}]"

    except OSError as e:
        logger.error(f"Failed to save note to {target_file}: {e}")
        raise OSError(f"Could not write note to file: {e}") from e
