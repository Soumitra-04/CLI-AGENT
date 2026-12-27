from typing import Optional

from langchain_groq import ChatGroq

from cli_agent.config import AppConfig, get_config
from cli_agent.utils.logging import get_logger

logger = get_logger("ai")


def get_llm_client(config: Optional[AppConfig] = None) -> ChatGroq:
    """Instantiate and return a ChatGroq client based on current configuration.

    Args:
        config: Optional AppConfig instance. If None, loaded via get_config().

    Returns:
        ChatGroq model instance.

    Raises:
        ValueError: If GROQ_API_KEY is not configured.
    """
    cfg = config if config is not None else get_config()
    cfg.validate_groq()

    logger.debug(f"Initializing ChatGroq with model {cfg.groq_model}")
    return ChatGroq(
        model=cfg.groq_model,
        api_key=cfg.groq_api_key,
    )


def ask_ai(prompt: str, config: Optional[AppConfig] = None) -> str:
    """Send a prompt to the Groq LLM and return the string response.

    Args:
        prompt: User's input prompt/question.
        config: Optional AppConfig instance.

    Returns:
        Response string from the AI model.

    Raises:
        ValueError: If prompt is empty or GROQ_API_KEY is missing.
        RuntimeError: If Groq API invocation fails.
    """
    cleaned_prompt = prompt.strip() if prompt else ""
    if not cleaned_prompt:
        raise ValueError("Prompt cannot be empty.")

    try:
        client = get_llm_client(config)
        logger.info("Sending request to Groq LLM...")
        response = client.invoke(cleaned_prompt)

        # Handle different response payload types
        if hasattr(response, "content"):
            content = response.content
            if isinstance(content, list):
                # Sometimes content can be a list of blocks
                return "".join(
                    str(b.get("text", b)) if isinstance(b, dict) else str(b)
                    for b in content
                )
            return str(content)
        return str(response)

    except ValueError:
        raise
    except Exception as e:
        logger.error(f"Groq API error: {e}")
        raise RuntimeError(
            f"AI service temporarily unavailable or encountered an error: {e}"
        ) from e
