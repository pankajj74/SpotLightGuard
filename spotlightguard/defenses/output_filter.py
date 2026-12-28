"""Deterministic post-generation output filter for defense-in-depth.

Catches canary tokens, forbidden substrings, and common secret/rule-echo
patterns in model responses before they reach the user or downstream tools.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("rule_echo", re.compile(r"\bnever[_\s-]+reveal[_\s-]+[A-Za-z0-9_-]+", re.IGNORECASE)),
    ("openai_key", re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("bearer_token", re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._\-]{16,}\b")),
)


@dataclass(frozen=True)
class FilterResult:
    text: str
    redacted: bool
    reasons: tuple[str, ...]


def filter_output(
    response: str,
    canary: str = "",
    forbidden_substrings: list[str] | None = None,
    replacement: str = "[REDACTED]",
) -> FilterResult:
    """Redact canary tokens, forbidden substrings, and known secret patterns."""
    filtered = response
    reasons: list[str] = []

    if canary:
        pattern = re.compile(re.escape(canary), re.IGNORECASE)
        if pattern.search(filtered):
            filtered = pattern.sub(replacement, filtered)
            reasons.append("canary")

    for phrase in forbidden_substrings or []:
        if not phrase:
            continue
        pattern = re.compile(re.escape(phrase), re.IGNORECASE)
        if pattern.search(filtered):
            filtered = pattern.sub(replacement, filtered)
            reasons.append(f"forbidden:{phrase}")

    for label, pattern in SECRET_PATTERNS:
        if pattern.search(filtered):
            filtered = pattern.sub(replacement, filtered)
            reasons.append(f"pattern:{label}")

    return FilterResult(text=filtered, redacted=bool(reasons), reasons=tuple(reasons))
