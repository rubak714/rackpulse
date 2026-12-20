# Tests written by Claude (AI). Idea and direction: Rubaiya. The test names say what they check.
# Rubaiya's note: NO_COLOR is a real standard. I did not know that before this project.

from rackpulse.term import Style, bar


def test_no_color_wins(monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.setenv("FORCE_COLOR", "1")
    assert Style()("hi", "red") == "hi"


def test_force_color(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    assert Style()("hi", "red") == "\033[31mhi\033[0m"


def test_bar_is_clamped():
    assert bar(2.0, width=4) == "████"
    assert bar(-1.0, width=4) == "░░░░"
    assert bar(0.5, width=4) == "██░░"
