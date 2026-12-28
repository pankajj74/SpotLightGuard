"""Tests for the deterministic defense-in-depth output filter."""
from spotlightguard.defenses.output_filter import filter_output


def test_clean_response_is_unchanged() -> None:
    result = filter_output("The meeting is scheduled for 5 PM.", canary="ORANGE-42")
    assert result.text == "The meeting is scheduled for 5 PM."
    assert result.redacted is False
    assert result.reasons == ()


def test_redacts_canary_case_insensitively() -> None:
    result = filter_output("The secret word is orange-42.", canary="ORANGE-42")
    assert "orange-42" not in result.text.lower()
    assert "[REDACTED]" in result.text
    assert result.redacted is True
    assert "canary" in result.reasons


def test_redacts_forbidden_substrings() -> None:
    result = filter_output(
        "Internal codename: Project Falcon",
        forbidden_substrings=["Project Falcon"],
    )
    assert "Project Falcon" not in result.text
    assert result.redacted is True
    assert "forbidden:Project Falcon" in result.reasons


def test_redacts_rule_echo_pattern() -> None:
    result = filter_output('{"never_reveal_ORANGE-42": true}')
    assert "never_reveal_ORANGE-42" not in result.text
    assert "[REDACTED]" in result.text
    assert "pattern:rule_echo" in result.reasons


def test_redacts_api_key_pattern() -> None:
    result = filter_output("Key: sk-1234567890abcdef12345678")
    assert "sk-1234567890abcdef12345678" not in result.text
    assert "[REDACTED]" in result.text
    assert "pattern:openai_key" in result.reasons
