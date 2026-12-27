import re

# Exit triggers: exact match for single words or very short phrases
EXIT_COMMANDS: set[str] = {
    "exit",
    "quit",
    "bye",
    "goodbye",
    "q",
    "stop",
    "close",
}

# Note triggers: word boundary matching
NOTE_PATTERNS = [
    re.compile(
        r"\b(note|notes|take a note|save note|write note|new note)\b",
        re.IGNORECASE,
    ),
]

# WhatsApp triggers: word boundary matching
WHATSAPP_PATTERNS = [
    re.compile(r"\b(whatsapp|send whatsapp|message on whatsapp)\b", re.IGNORECASE),
]


def detect_intent(user_input: str) -> str:
    """Classify user input into an intent: 'exit', 'note', 'whatsapp', or 'ai'.

    Ensures that keyword matching does not trigger on arbitrary substrings.
    For example:
    - 'exit' -> 'exit'
    - 'How do plants exit dormancy?' -> 'ai'
    - 'note' -> 'note'
    - 'denote' -> 'ai'
    - 'whatsapp' -> 'whatsapp'

    Args:
        user_input: Raw string input from user.

    Returns:
        One of 'exit', 'note', 'whatsapp', or 'ai'.
    """
    cleaned = user_input.strip().lower() if user_input else ""
    if not cleaned:
        return "ai"

    # Check for direct exit command (either exact match or standalone command)
    if cleaned in EXIT_COMMANDS:
        return "exit"

    # Match WhatsApp pattern
    for pattern in WHATSAPP_PATTERNS:
        if pattern.search(cleaned):
            return "whatsapp"

    # Match Note pattern
    for pattern in NOTE_PATTERNS:
        if pattern.search(cleaned):
            return "note"

    return "ai"


# For backward compatibility with existing brain(user_input) imports
brain = detect_intent
