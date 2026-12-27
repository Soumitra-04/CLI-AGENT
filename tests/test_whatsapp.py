import datetime

import pytest

from cli_agent.tools.whatsapp import (
    calculate_schedule_time,
    send_whatsapp,
    validate_message,
    validate_phone_number,
)


def test_validate_phone_number():
    assert validate_phone_number("+1234567890") == "+1234567890"
    with pytest.raises(ValueError, match="Invalid phone number"):
        validate_phone_number("12345")
    with pytest.raises(ValueError, match="cannot be empty"):
        validate_phone_number("")


def test_validate_phone_number_valid_variants():
    for valid in ("+1234567890", "+442079460958", "+123456789012345"):
        expected = valid.replace(" ", "").replace("-", "")
        assert validate_phone_number(valid) == expected, valid


def test_validate_phone_number_invalid_variants():
    for invalid in ("12345", "abcdefghij", "+123", "001234567890", "+1-800"):
        with pytest.raises(ValueError):
            validate_phone_number(invalid)


def test_validate_phone_number_empty_and_whitespace():
    for bad in ("", "   ", "\t", None):
        with pytest.raises(ValueError, match="cannot be empty"):
            validate_phone_number(bad)


def test_validate_message():
    assert validate_message("Hello") == "Hello"
    with pytest.raises(ValueError, match="cannot be empty"):
        validate_message("   ")


def test_validate_message_variants():
    assert validate_message("  Hello World  ") == "Hello World"
    assert validate_message("Hi there!") == "Hi there!"


def test_validate_message_empty_and_whitespace():
    for bad in ("", "   ", "\t\n", None):
        with pytest.raises(ValueError, match="cannot be empty"):
            validate_message(bad)


def test_calculate_schedule_time():
    now = datetime.datetime(2025, 1, 1, 10, 0)
    hour, minute = calculate_schedule_time(now, lead_minutes=5)
    assert hour == 10
    assert minute == 5


def test_calculate_schedule_time_rollover_hour():
    now = datetime.datetime(2025, 1, 1, 10, 58)
    hour, minute = calculate_schedule_time(now, lead_minutes=5)
    assert hour == 11
    assert minute == 3


def test_calculate_schedule_time_rollover_day():
    now = datetime.datetime(2025, 1, 1, 23, 59)
    hour, minute = calculate_schedule_time(now, lead_minutes=2)
    assert hour == 0
    assert minute == 1


def test_calculate_schedule_time_rollover_year():
    now = datetime.datetime(2025, 12, 31, 23, 59)
    hour, minute = calculate_schedule_time(now, lead_minutes=2)
    assert hour == 0
    assert minute == 1


def test_calculate_schedule_time_default_lead_minutes():
    now = datetime.datetime(2025, 1, 1, 10, 0)
    hour, minute = calculate_schedule_time(now)
    assert hour == 10
    assert minute == 2


def test_send_whatsapp_invalid_phone():
    with pytest.raises(ValueError, match="Invalid phone number"):
        send_whatsapp("12345", "Hello")


def test_send_whatsapp_empty_message():
    with pytest.raises(ValueError, match="cannot be empty"):
        send_whatsapp("+1234567890", "   ")


def test_send_whatsapp_never_reports_success_on_failure(mocker):
    """Unsuccessful WhatsApp operations must not be reported as successful."""
    mock_pywhatkit = mocker.MagicMock()
    mock_pywhatkit.sendwhatmsg.side_effect = Exception("Network error")
    mocker.patch.dict("sys.modules", {"pywhatkit": mock_pywhatkit})

    with pytest.raises(RuntimeError, match="Failed to send WhatsApp message"):
        send_whatsapp("+1234567890", "Hello")


def test_send_whatsapp_success(mocker):
    """Successful WhatsApp operations report success."""
    mock_pywhatkit = mocker.MagicMock()
    mock_pywhatkit.sendwhatmsg.return_value = None
    mocker.patch.dict("sys.modules", {"pywhatkit": mock_pywhatkit})

    result = send_whatsapp("+1234567890", "Hello")

    assert "scheduled successfully" in result
    assert "+1234567890" in result
    mock_pywhatkit.sendwhatmsg.assert_called_once()
