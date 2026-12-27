"""Conversation history management and safe error handling for Group 4 chat UI.

This module intentionally separates conversation-state management and error
handling from model inference so another team member can plug in the real
``microsoft/Phi-4-mini-instruct`` responder without modifying UI logic.

Model integration contract
--------------------------
A responder callable must accept:
    responder(message: str, history: list[Message]) -> str

- ``message`` is the validated, stripped text of the latest user turn.
- ``history`` is a shallow copy of previous successful turns only (it does NOT
  include the current ``message``), formatted as Gradio 6 message dicts:
  ``{"role": "user" | "assistant", "content": "..."}``.
- It must return a non-empty string response.
"""

from __future__ import annotations

import logging
import socket
from collections.abc import Callable
from typing import Literal, TypedDict

logger = logging.getLogger(__name__)


class Message(TypedDict):
    role: Literal["user", "assistant"]
    content: str


ModelResponder = Callable[[str, list[Message]], str]

EMPTY_INPUT_MESSAGE = "Please enter a message before sending."
GENERIC_ERROR_MESSAGE = (
    "Sorry, I couldn't generate a response right now. "
    "Your previous conversation has been preserved. Please try again."
)
CONNECTION_ERROR_MESSAGE = (
    "Unable to reach the assistant right now due to a connection issue. "
    "Your previous conversation has been preserved. Please try again."
)
TIMEOUT_ERROR_MESSAGE = (
    "The assistant took too long to respond and the request timed out. "
    "Your previous conversation has been preserved. Please try again."
)
INVALID_RESPONSE_MESSAGE = (
    "The assistant returned an empty or invalid response. "
    "Your previous conversation has been preserved. Please try again."
)

_TRANSIENT_ERRORS = (ConnectionError, TimeoutError, socket.timeout)


def _extract_text_content(content: object) -> str | None:
    """Extract plain text from Gradio 6 message content.

    Gradio 6.x ``gr.Chatbot.preprocess`` passes message ``content`` as a list of
    content-block dicts (e.g. ``[{"type": "text", "text": "Hello"}]``), while
    direct Python callers may pass a plain ``str``.
    """
    if isinstance(content, str):
        return content

    if isinstance(content, dict):
        if content.get("type") == "text" and isinstance(content.get("text"), str):
            return content["text"]
        return None

    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif (
                isinstance(block, dict)
                and block.get("type") == "text"
                and isinstance(block.get("text"), str)
            ):
                parts.append(block["text"])
        if parts:
            return "\n".join(parts)
        return None

    return None


def normalize_history(history: list[dict] | None) -> list[Message]:
    """Return a clean, copied list of valid user/assistant message dicts."""
    if not history:
        return []

    cleaned: list[Message] = []
    for item in history:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        text = _extract_text_content(item.get("content"))
        if role in ("user", "assistant") and text is not None:
            cleaned.append({"role": role, "content": text})
    return cleaned


def sanitize_message(text: str | None) -> str:
    """Strip surrounding whitespace from user input."""
    if not isinstance(text, str):
        return ""
    return text.strip()


def classify_error(exc: Exception) -> str:
    """Map an exception to a safe, user-friendly error message.

    Never includes raw exception text, stack traces, API keys, or secrets.
    """
    if isinstance(exc, (TimeoutError, socket.timeout)):
        return TIMEOUT_ERROR_MESSAGE
    if isinstance(exc, ConnectionError):
        return CONNECTION_ERROR_MESSAGE
    if exc.__class__.__name__.lower().find("timeout") != -1:
        return TIMEOUT_ERROR_MESSAGE
    if exc.__class__.__name__.lower().find("connection") != -1:
        return CONNECTION_ERROR_MESSAGE
    return GENERIC_ERROR_MESSAGE


def _invoke_responder(
    message: str,
    history: list[Message],
    responder: ModelResponder,
    max_retries: int = 0,
) -> tuple[str | None, str | None]:
    """Invoke the responder with bounded retries for transient network errors.

    Returns ``(response_text, error_message)``.
    """
    attempts = max(0, max_retries) + 1
    last_error: Exception | None = None

    for attempt in range(1, attempts + 1):
        try:
            # Pass a copy of history so responders cannot mutate UI state.
            history_copy: list[Message] = [dict(m) for m in history]  # type: ignore[misc]
            response = responder(message, history_copy)
        except Exception as exc:
            last_error = exc
            logger.warning(
                "Model responder failed (attempt %d/%d): %s",
                attempt,
                attempts,
                type(exc).__name__,
            )
            if attempt < attempts and isinstance(exc, _TRANSIENT_ERRORS):
                continue
            return None, classify_error(exc)

        if not isinstance(response, str) or not response.strip():
            logger.warning("Model responder returned an empty or non-string value.")
            return None, INVALID_RESPONSE_MESSAGE

        return response.strip(), None

    return None, classify_error(last_error) if last_error else GENERIC_ERROR_MESSAGE


def handle_user_message(
    user_message: str | None,
    history: list[dict] | None,
    responder: ModelResponder,
    *,
    max_retries: int = 0,
) -> tuple[list[Message], str, str, str | None]:
    """Process a user message safely while preserving conversation history.

    Returns a 4-tuple for Gradio outputs:
        ``(updated_history, cleared_textbox, error_status, pending_retry_message)``
    """
    current_history = normalize_history(history)
    cleaned_message = sanitize_message(user_message)

    if not cleaned_message:
        return current_history, "", EMPTY_INPUT_MESSAGE, None

    response_text, error_message = _invoke_responder(
        cleaned_message,
        current_history,
        responder,
        max_retries=max_retries,
    )

    if error_message is not None or response_text is None:
        return current_history, "", error_message or GENERIC_ERROR_MESSAGE, cleaned_message

    updated_history: list[Message] = [
        *current_history,
        {"role": "user", "content": cleaned_message},
        {"role": "assistant", "content": response_text},
    ]
    return updated_history, "", "", None


def retry_last_message(
    pending_message: str | None,
    history: list[dict] | None,
    responder: ModelResponder,
    *,
    max_retries: int = 0,
) -> tuple[list[Message], str, str, str | None]:
    """Retry the most recent failed user message if one is stored."""
    current_history = normalize_history(history)
    cleaned_pending = sanitize_message(pending_message)
    if not cleaned_pending:
        return current_history, "", "", None

    return handle_user_message(
        cleaned_pending,
        current_history,
        responder,
        max_retries=max_retries,
    )


def reset_conversation() -> tuple[list[Message], str, str, None]:
    """Clear conversation history, input box, error notice, and retry state."""
    return [], "", "", None


def mock_responder(message: str, history: list[Message]) -> str:
    """Temporary placeholder responder used until the AI model team integrates
    ``microsoft/Phi-4-mini-instruct``.

    Does not download or load any model weights.
    """
    turn_number = (len(history) // 2) + 1
    return (
        f"[Mock reply #{turn_number}] Received: \"{message}\". "
        "Model integration is pending."
    )
