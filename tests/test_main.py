"""Tests for the CLI main interaction flow.

All input() calls and external services are mocked. No test ever
contacts the Groq API, opens WhatsApp Web, or reads real user data.
"""

import pytest

from cli_agent.config import AppConfig
from cli_agent.main import handle_ai, handle_note, handle_whatsapp, run_cli


@pytest.fixture
def config(tmp_path):
    return AppConfig(
        groq_api_key="test-key",
        groq_model="test-model",
        log_level="WARNING",
        memory_dir=tmp_path / "memory",
        notes_file=tmp_path / "memory" / "notes.txt",
    )


# ---------------------------------------------------------------------------
# run_cli: main loop behaviour
# ---------------------------------------------------------------------------


def test_run_cli_exit_immediately(mocker, config, capsys):
    mocker.patch("builtins.input", side_effect=["exit"])
    run_cli(config=config)
    out = capsys.readouterr().out
    assert "Goodbye!" in out


def test_run_cli_eof_exits_cleanly(mocker, config, capsys):
    mocker.patch("builtins.input", side_effect=EOFError)
    run_cli(config=config)
    out = capsys.readouterr().out
    assert "Goodbye!" in out


def test_run_cli_keyboard_interrupt_exits_cleanly(mocker, config, capsys):
    mocker.patch("builtins.input", side_effect=KeyboardInterrupt)
    run_cli(config=config)
    out = capsys.readouterr().out
    assert "Goodbye!" in out


def test_run_cli_empty_input_loops(mocker, config):
    inputs = iter(["", "  ", "exit"])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    note_handler = mocker.patch("cli_agent.main.handle_note")
    run_cli(config=config)
    note_handler.assert_not_called()


def test_run_cli_routes_note_intent(mocker, config):
    mocker.patch("builtins.input", side_effect=["note", "exit"])
    note_handler = mocker.patch("cli_agent.main.handle_note")
    run_cli(config=config)
    note_handler.assert_called_once_with(config)


def test_run_cli_routes_whatsapp_intent(mocker, config):
    mocker.patch("builtins.input", side_effect=["whatsapp", "exit"])
    wa_handler = mocker.patch("cli_agent.main.handle_whatsapp")
    run_cli(config=config)
    wa_handler.assert_called_once()


def test_run_cli_routes_ai_intent(mocker, config, capsys):
    mocker.patch("builtins.input", side_effect=["what is 2+2", "exit"])
    ask = mocker.patch("cli_agent.main.ask_ai", return_value="4")
    run_cli(config=config)
    ask.assert_called_once()
    out = capsys.readouterr().out
    assert "4" in out


def test_run_cli_ai_error_recovers(mocker, config, capsys):
    """A failing AI call must not crash the loop; user can continue."""
    inputs = iter(["hello", "exit"])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    mocker.patch("cli_agent.main.ask_ai", side_effect=RuntimeError("boom"))
    run_cli(config=config)
    out = capsys.readouterr().out
    assert "AI Error" in out
    assert "Goodbye!" in out


def test_run_cli_ai_config_error(mocker, config, capsys):
    inputs = iter(["hello", "exit"])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    mocker.patch(
        "cli_agent.main.ask_ai", side_effect=ValueError("GROQ_API_KEY is not set")
    )
    run_cli(config=config)
    out = capsys.readouterr().out
    assert "Configuration error" in out


def test_run_cli_unexpected_error_recovers(mocker, config, capsys):
    """An unexpected exception inside the loop is caught and the loop continues."""
    inputs = iter(["note", "exit"])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    mocker.patch("cli_agent.main.handle_note", side_effect=Exception("kaboom"))
    run_cli(config=config)
    out = capsys.readouterr().out
    assert "unexpected error occurred" in out
    assert "Goodbye!" in out


# ---------------------------------------------------------------------------
# handle_note
# ---------------------------------------------------------------------------


def test_handle_note_saves(mocker, config, capsys):
    mocker.patch("builtins.input", return_value="remember the milk")
    handle_note(config)
    assert config.notes_file.exists()
    assert "remember the milk" in config.notes_file.read_text()
    out = capsys.readouterr().out
    assert "Note saved successfully" in out


def test_handle_note_creates_memory_dir(mocker, config):
    assert not config.memory_dir.exists()
    mocker.patch("builtins.input", return_value="dir test")
    handle_note(config)
    assert config.memory_dir.exists()


def test_handle_note_empty_input_not_saved(mocker, config, capsys):
    mocker.patch("builtins.input", return_value="   ")
    handle_note(config)
    assert not config.notes_file.exists()
    out = capsys.readouterr().out
    assert "cannot be empty" in out


def test_handle_note_write_error_reported(mocker, config, capsys):
    mocker.patch("builtins.input", return_value="doomed note")
    mocker.patch("cli_agent.main.save_note", side_effect=OSError("disk full"))
    handle_note(config)
    out = capsys.readouterr().out
    assert "Error saving note" in out
    assert "success" not in out.lower()


# ---------------------------------------------------------------------------
# handle_whatsapp
# ---------------------------------------------------------------------------


def test_handle_whatsapp_confirmation_success(mocker, capsys):
    inputs = iter(["+1234567890", "Hello there", "y"])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    send = mocker.patch("cli_agent.main.send_whatsapp", return_value="sent!")
    handle_whatsapp()
    send.assert_called_once_with("+1234567890", "Hello there")
    out = capsys.readouterr().out
    assert "sent!" in out


def test_handle_whatsapp_cancellation(mocker, capsys):
    inputs = iter(["+1234567890", "Hello there", "n"])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    send = mocker.patch("cli_agent.main.send_whatsapp")
    handle_whatsapp()
    send.assert_not_called()
    out = capsys.readouterr().out
    assert "Operation cancelled" in out


def test_handle_whatsapp_cancellation_is_default(mocker, capsys):
    """Pressing enter (empty confirm) must cancel — never send."""
    inputs = iter(["+1234567890", "Hello there", ""])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    send = mocker.patch("cli_agent.main.send_whatsapp")
    handle_whatsapp()
    send.assert_not_called()
    out = capsys.readouterr().out
    assert "Operation cancelled" in out


def test_handle_whatsapp_yes_uppercase(mocker):
    inputs = iter(["+1234567890", "Hello", "YES"])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    send = mocker.patch("cli_agent.main.send_whatsapp", return_value="sent!")
    handle_whatsapp()
    send.assert_called_once()


def test_handle_whatsapp_invalid_phone_never_sends(mocker, capsys):
    inputs = iter(["not-a-phone", "Hello", "y"])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    send = mocker.patch("cli_agent.main.send_whatsapp")
    handle_whatsapp()
    send.assert_not_called()
    out = capsys.readouterr().out
    assert "Input error" in out


def test_handle_whatsapp_empty_message_never_sends(mocker, capsys):
    inputs = iter(["+1234567890", "   ", "y"])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    send = mocker.patch("cli_agent.main.send_whatsapp")
    handle_whatsapp()
    send.assert_not_called()
    out = capsys.readouterr().out
    assert "Input error" in out


def test_handle_whatsapp_runtime_error_never_success(mocker, capsys):
    inputs = iter(["+1234567890", "Hello", "y"])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    mocker.patch("cli_agent.main.send_whatsapp", side_effect=RuntimeError("web failed"))
    handle_whatsapp()
    out = capsys.readouterr().out
    assert "Error" in out
    assert "scheduled successfully" not in out


def test_handle_whatsapp_unexpected_error(mocker, capsys):
    inputs = iter(["+1234567890", "Hello", "y"])
    mocker.patch("builtins.input", side_effect=lambda *_: next(inputs))
    mocker.patch("cli_agent.main.send_whatsapp", side_effect=Exception("kaboom"))
    handle_whatsapp()
    out = capsys.readouterr().out
    assert "unexpected error occurred" in out


# ---------------------------------------------------------------------------
# handle_ai
# ---------------------------------------------------------------------------


def test_handle_ai_success(mocker, config, capsys):
    mocker.patch("cli_agent.main.ask_ai", return_value="42")
    handle_ai("meaning of life?", config)
    out = capsys.readouterr().out
    assert "42" in out


def test_handle_ai_runtime_error(mocker, config, capsys):
    mocker.patch("cli_agent.main.ask_ai", side_effect=RuntimeError("timeout"))
    handle_ai("hello", config)
    out = capsys.readouterr().out
    assert "AI Error" in out


def test_handle_ai_value_error(mocker, config, capsys):
    mocker.patch("cli_agent.main.ask_ai", side_effect=ValueError("bad config"))
    handle_ai("hello", config)
    out = capsys.readouterr().out
    assert "Configuration error" in out


def test_handle_ai_unexpected_error(mocker, config, capsys):
    mocker.patch("cli_agent.main.ask_ai", side_effect=Exception("kaboom"))
    handle_ai("hello", config)
    out = capsys.readouterr().out
    assert "unexpected error occurred while contacting AI" in out
