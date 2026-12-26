"""Shared defense interface."""
from typing import Protocol


class Defense(Protocol):
    def apply(self, text: str) -> str: ...
