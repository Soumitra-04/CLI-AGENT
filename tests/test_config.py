from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from cli_agent.config import get_config


def test_config_defaults():
    config = get_config(project_root=Path("/tmp"))
    assert config.memory_dir == Path("/tmp/memory")
    assert config.notes_file == Path("/tmp/memory/notes.txt")
    assert config.groq_model == "llama-3.3-70b-versatile"


def test_config_custom_project_root(tmp_path):
    config = get_config(project_root=tmp_path)
    assert config.memory_dir == tmp_path / "memory"
    assert config.notes_file == tmp_path / "memory" / "notes.txt"


def test_config_groq_api_key_from_env(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key-123")
    config = get_config(project_root=Path("/tmp"))
    assert config.groq_api_key == "test-key-123"


def test_config_groq_model_from_env(monkeypatch):
    monkeypatch.setenv("GROQ_MODEL", "custom-model")
    config = get_config(project_root=Path("/tmp"))
    assert config.groq_model == "custom-model"


def test_config_log_level_from_env(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    config = get_config(project_root=Path("/tmp"))
    assert config.log_level == "DEBUG"


def test_config_missing_api_key():
    config = get_config(project_root=Path("/tmp"), groq_api_key="dummy")
    assert config.groq_api_key == "dummy"


def test_config_missing_api_key_raises_on_validate(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    config = get_config(project_root=Path("/tmp"), groq_api_key=None)
    with pytest.raises(ValueError, match="GROQ_API_KEY is not set"):
        config.validate_groq()


def test_config_empty_api_key_raises_on_validate():
    config = get_config(project_root=Path("/tmp"), groq_api_key="   ")
    with pytest.raises(ValueError, match="GROQ_API_KEY is not set"):
        config.validate_groq()


def test_config_missing_api_key_with_env_cleared(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    config = get_config(project_root=Path("/tmp"))
    assert config.groq_api_key is None


def test_config_override_precedence(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "from-env")
    config = get_config(project_root=Path("/tmp"), groq_api_key="explicit")
    assert config.groq_api_key == "explicit"


def test_config_frozen():
    config = get_config(project_root=Path("/tmp"))
    with pytest.raises(FrozenInstanceError):
        config.groq_model = "changed"
