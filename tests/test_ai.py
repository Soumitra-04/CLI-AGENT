from pathlib import Path

import pytest

from cli_agent.ai.llm import ask_ai, get_llm_client
from cli_agent.config import AppConfig, get_config


def test_ask_ai_empty_prompt():
    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        ask_ai("")


def test_ask_ai_whitespace_only_prompt():
    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        ask_ai("   ")


def test_ask_ai_no_api_key():
    config = AppConfig(
        groq_api_key=None,
        groq_model="test",
        log_level="INFO",
        memory_dir=Path("."),
        notes_file=Path("."),
    )

    with pytest.raises(ValueError, match="GROQ_API_KEY is not set"):
        ask_ai("hello", config=config)


def test_ask_ai_empty_api_key():
    config = AppConfig(
        groq_api_key="",
        groq_model="test",
        log_level="INFO",
        memory_dir=Path("."),
        notes_file=Path("."),
    )

    with pytest.raises(ValueError, match="GROQ_API_KEY is not set"):
        ask_ai("hello", config=config)


def test_ask_ai_mocked_groq_response(mocker):
    mock_client = mocker.MagicMock()
    mock_client.invoke.return_value.content = "Paris is the capital of France."
    mocker.patch("cli_agent.ai.llm.get_llm_client", return_value=mock_client)

    config = AppConfig(
        groq_api_key="test-key",
        groq_model="test-model",
        log_level="INFO",
        memory_dir=Path("."),
        notes_file=Path("."),
    )

    response = ask_ai("What is the capital of France?", config=config)
    assert response == "Paris is the capital of France."


def test_ask_ai_mocked_groq_response_list_content(mocker):
    mock_client = mocker.MagicMock()
    mock_client.invoke.return_value.content = [{"text": "Hello"}, {"text": " world"}]
    mocker.patch("cli_agent.ai.llm.get_llm_client", return_value=mock_client)

    config = AppConfig(
        groq_api_key="test-key",
        groq_model="test-model",
        log_level="INFO",
        memory_dir=Path("."),
        notes_file=Path("."),
    )

    response = ask_ai("Say hello", config=config)
    assert response == "Hello world"


def test_ask_ai_api_failure(mocker):
    mock_client = mocker.MagicMock()
    mock_client.invoke.side_effect = Exception("API rate limit exceeded")
    mocker.patch("cli_agent.ai.llm.get_llm_client", return_value=mock_client)

    config = AppConfig(
        groq_api_key="test-key",
        groq_model="test-model",
        log_level="INFO",
        memory_dir=Path("."),
        notes_file=Path("."),
    )

    with pytest.raises(RuntimeError, match="AI service temporarily unavailable"):
        ask_ai("Hello", config=config)


def test_ask_ai_missing_credentials(mocker):
    """Missing credentials should never be silently ignored."""
    mock_client = mocker.MagicMock()
    mock_client.invoke.side_effect = Exception("401 Unauthorized: Invalid API key")
    mocker.patch("cli_agent.ai.llm.get_llm_client", return_value=mock_client)

    config = AppConfig(
        groq_api_key="invalid-key",
        groq_model="test-model",
        log_level="INFO",
        memory_dir=Path("."),
        notes_file=Path("."),
    )

    with pytest.raises(RuntimeError):
        ask_ai("Hello", config=config)


def test_get_llm_client_missing_api_key():
    config = AppConfig(
        groq_api_key=None,
        groq_model="test",
        log_level="INFO",
        memory_dir=Path("."),
        notes_file=Path("."),
    )

    with pytest.raises(ValueError, match="GROQ_API_KEY is not set"):
        get_llm_client(config)


def test_get_llm_client_uses_env_key(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "env-key")
    config = get_config(project_root=Path("/tmp"))
    # get_llm_client should resolve key from config
    client = get_llm_client(config)
    assert client is not None
