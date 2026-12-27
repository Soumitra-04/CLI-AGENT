import logging
import os
import sys
from typing import Optional

_configured = False


def setup_logging(log_level: Optional[str] = None) -> logging.Logger:
    """Configure structured logging for CLI-AGENT.

    Args:
        log_level: Optional log level string (e.g. 'DEBUG', 'INFO', 'WARNING').
                   Defaults to the LOG_LEVEL environment variable or 'WARNING'.

    Returns:
        The root or application logger configured.
    """
    global _configured
    level_name = (log_level or os.getenv("LOG_LEVEL", "WARNING")).upper()
    numeric_level = getattr(logging, level_name, logging.INFO)

    logger = logging.getLogger("cli_agent")

    if not _configured:
        logger.setLevel(numeric_level)
        handler = logging.StreamHandler(sys.stderr)
        handler.setLevel(numeric_level)
        formatter = logging.Formatter(
            fmt="[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False
        _configured = True
    else:
        logger.setLevel(numeric_level)

    return logger


def get_logger(name: str) -> logging.Logger:
    """Get a child logger under the cli_agent namespace."""
    return logging.getLogger(f"cli_agent.{name}")
