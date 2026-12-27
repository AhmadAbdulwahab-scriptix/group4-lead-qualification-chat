"""Minimal model interface used by the lead agent."""
from typing import Protocol


class ModelUnavailableError(Exception):
    """The local model runtime is not installed, unavailable, or failed to answer."""


class ModelBackend(Protocol):
    def generate(self, messages: list[dict]) -> str: ...
    def warm_up(self) -> None: ...
    def is_ready(self) -> bool: ...
