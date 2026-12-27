import datetime
import re

from cli_agent.utils.logging import get_logger

logger = get_logger("whatsapp")

# E.164-like phone number regex: + followed by 7 to 15 digits
PHONE_REGEX = re.compile(r"^\+[1-9]\d{6,14}$")


def validate_phone_number(phone_number: str) -> str:
    """Validate and normalize a phone number for WhatsApp.

    Must include a country code starting with '+' (e.g. +1234567890).

    Args:
        phone_number: Input phone number string.

    Returns:
        Stripped valid phone number string.

    Raises:
        ValueError: If the phone number is invalid.
    """
    cleaned = (
        phone_number.strip().replace(" ", "").replace("-", "") if phone_number else ""
    )
    if not cleaned:
        raise ValueError("Phone number cannot be empty.")

    if not PHONE_REGEX.match(cleaned):
        raise ValueError(
            f"Invalid phone number format: '{phone_number}'. "
            "Please include the country code starting with '+' "
            "(e.g., +1234567890)."
        )

    return cleaned


def validate_message(message: str) -> str:
    """Validate WhatsApp message content.

    Args:
        message: Input message text.

    Returns:
        Stripped valid message string.

    Raises:
        ValueError: If message is empty or whitespace only.
    """
    cleaned = message.strip() if message else ""
    if not cleaned:
        raise ValueError("Message content cannot be empty.")
    return cleaned


def calculate_schedule_time(
    current_time: datetime.datetime,
    lead_minutes: int = 2,
) -> tuple[int, int]:
    """Calculate the target hour and minute for WhatsApp scheduling
    with rollover handling.

    Args:
        current_time: The current datetime.
        lead_minutes: Number of minutes into the future to schedule (default 2 min).

    Returns:
        Tuple of (hour, minute).
    """
    scheduled_time = current_time + datetime.timedelta(minutes=lead_minutes)
    return scheduled_time.hour, scheduled_time.minute


def send_whatsapp(
    phone_number: str,
    message: str,
    wait_time: int = 15,
    lead_minutes: int = 2,
) -> str:
    """Send a WhatsApp message via PyWhatKit.

    Args:
        phone_number: Recipient's phone number with country code
            (e.g. +1234567890).
        message: The message text.
        wait_time: Seconds to wait for WhatsApp Web to load before typing.
        lead_minutes: Minutes ahead to schedule the message
            (PyWhatKit requires scheduling).

    Returns:
        Success confirmation string.

    Raises:
        ValueError: If phone number or message validation fails.
        RuntimeError: If pywhatkit fails or raises an error.
    """
    valid_phone = validate_phone_number(phone_number)
    valid_msg = validate_message(message)

    now = datetime.datetime.now()
    hour, minute = calculate_schedule_time(now, lead_minutes=lead_minutes)

    logger.info(
        f"Scheduling WhatsApp message to {valid_phone} at {hour:02d}:{minute:02d}"
    )

    try:
        import pywhatkit

        pywhatkit.sendwhatmsg(
            phone_no=valid_phone,
            message=valid_msg,
            time_hour=hour,
            time_min=minute,
            wait_time=wait_time,
            tab_close=False,
        )
        return (
            f"WhatsApp message scheduled successfully to {valid_phone} "
            f"for {hour:02d}:{minute:02d}."
        )
    except Exception as e:
        logger.error(f"WhatsApp sending failed: {e}")
        raise RuntimeError(f"Failed to send WhatsApp message: {e}") from e
