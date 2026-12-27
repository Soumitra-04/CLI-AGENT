import pytest

from cli_agent.tools.notes import save_note


def test_save_note_success(tmp_path):
    notes_file = tmp_path / "notes.txt"
    result = save_note("Test note", notes_file=notes_file)

    assert "Note saved successfully" in result
    assert notes_file.exists()
    content = notes_file.read_text()
    assert "[20" in content  # Basic check for timestamp
    assert "Test note" in content


def test_save_note_creates_parent_directory(tmp_path):
    notes_file = tmp_path / "subdir" / "deep" / "notes.txt"
    result = save_note("Deep note", notes_file=notes_file)

    assert "Note saved successfully" in result
    assert notes_file.exists()
    assert "Deep note" in notes_file.read_text()


def test_save_note_creates_multiple_notes_in_same_file(tmp_path):
    notes_file = tmp_path / "notes.txt"
    save_note("First note", notes_file=notes_file)
    save_note("Second note", notes_file=notes_file)

    content = notes_file.read_text()
    assert "First note" in content
    assert "Second note" in content
    # Should have two entries (two timestamps)
    assert content.count("[20") == 2


def test_save_note_empty_raises():
    with pytest.raises(ValueError, match="Note content cannot be empty"):
        save_note("")


def test_save_note_whitespace_only_raises():
    with pytest.raises(ValueError, match="Note content cannot be empty"):
        save_note("   ")


def test_save_note_tab_newline_only_raises():
    with pytest.raises(ValueError, match="Note content cannot be empty"):
        save_note("\t\n")


def test_save_note_includes_timestamp(tmp_path):
    notes_file = tmp_path / "notes.txt"
    save_note("Timestamp test", notes_file=notes_file)

    content = notes_file.read_text()
    import datetime

    today = datetime.datetime.now().strftime("%Y-%m-%d")
    assert today in content


def test_save_note_handles_long_text(tmp_path):
    notes_file = tmp_path / "notes.txt"
    long_text = "A" * 10000
    result = save_note(long_text, notes_file=notes_file)

    assert "Note saved successfully" in result
    assert long_text in notes_file.read_text()


def test_save_note_handles_special_characters(tmp_path):
    notes_file = tmp_path / "notes.txt"
    special_text = "Note with émojis 🚀 and spéciål chärs"
    result = save_note(special_text, notes_file=notes_file)

    assert "Note saved successfully" in result
    content = notes_file.read_text(encoding="utf-8")
    assert special_text in content


def test_save_note_os_error_raises(tmp_path):
    """Simulate an OSError by pointing at a read-only directory."""
    import platform

    if platform.system() == "Windows":
        pytest.skip("OSError simulation not reliable on Windows")

    notes_file = tmp_path / "readonly" / "notes.txt"
    # Make parent read-only after creation
    notes_file.parent.mkdir(parents=True)
    notes_file.parent.chmod(0o444)

    try:
        with pytest.raises(OSError, match="Could not write note to file"):
            save_note("Should fail", notes_file=notes_file)
    finally:
        notes_file.parent.chmod(0o755)
