from cli_agent.brain import detect_intent


def test_detect_intent_exit():
    assert detect_intent("exit") == "exit"
    assert detect_intent("quit") == "exit"
    assert detect_intent("bye") == "exit"


def test_detect_intent_exit_all_commands():
    for cmd in ("exit", "quit", "bye", "goodbye", "q", "stop", "close"):
        assert detect_intent(cmd) == "exit", f"'{cmd}' should map to exit"


def test_detect_intent_exit_case_insensitive():
    assert detect_intent("EXIT") == "exit"
    assert detect_intent("Quit") == "exit"
    assert detect_intent("Bye") == "exit"


def test_detect_intent_exit_with_whitespace():
    assert detect_intent("  exit  ") == "exit"
    assert detect_intent("\tquit\n") == "exit"


def test_detect_intent_note():
    assert detect_intent("note") == "note"
    assert detect_intent("take a note") == "note"


def test_detect_intent_note_variants():
    for phrase in ("notes", "save note", "write note", "new note"):
        assert detect_intent(phrase) == "note", f"'{phrase}' should map to note"


def test_detect_intent_note_case_insensitive():
    assert detect_intent("NOTE") == "note"
    assert detect_intent("Take A Note") == "note"


def test_detect_intent_whatsapp():
    assert detect_intent("whatsapp") == "whatsapp"
    assert detect_intent("send whatsapp") == "whatsapp"


def test_detect_intent_whatsapp_variants():
    for phrase in ("message on whatsapp",):
        assert detect_intent(phrase) == "whatsapp", f"'{phrase}' should map to whatsapp"


def test_detect_intent_whatsapp_case_insensitive():
    assert detect_intent("WHATSAPP") == "whatsapp"
    assert detect_intent("Send Whatsapp") == "whatsapp"


def test_detect_intent_ai():
    assert detect_intent("what is the capital of France?") == "ai"
    assert detect_intent("How do plants exit dormancy?") == "ai"  # Should not be exit
    assert (
        detect_intent("denote something") == "ai"
    )  # "note" is substring but not word boundary
    assert detect_intent("this is a note for later") == "note"  # "note" is a word here


def test_detect_intent_ai_unrecognized():
    assert detect_intent("something random") == "ai"
    assert detect_intent("hello world") == "ai"
    assert detect_intent("tell me a joke") == "ai"


def test_detect_intent_ai_with_keyword_substrings():
    # Partial words should not trigger intents
    assert detect_intent("denote") == "ai"
    assert detect_intent("notesy") == "ai"
    assert detect_intent("whatsapp business") == "whatsapp"  # contains whatsapp word
    # "exit sign" - "exit" is standalone here but intent routing checks exact
    # match for exit commands, so it is treated as AI input.
    assert detect_intent("exit sign") == "ai"


def test_detect_intent_empty_input():
    assert detect_intent("") == "ai"
    assert detect_intent("   ") == "ai"
    assert detect_intent("\t\n") == "ai"


def test_detect_intent_none_input():
    assert detect_intent(None) == "ai"


def test_detect_intent_mixed_case():
    assert detect_intent("Exit") == "exit"
    assert detect_intent("NoTe") == "note"
    assert detect_intent("whatsapp") == "whatsapp"
    assert detect_intent("WhatsApp") == "whatsapp"
    assert detect_intent("hello") == "ai"
