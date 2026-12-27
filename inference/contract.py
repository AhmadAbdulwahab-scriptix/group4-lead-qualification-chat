"""Validated input/output contract and safe merging for chat inference."""

from __future__ import annotations

from typing import Literal, TypedDict

LeadField = Literal["business_type", "needs", "challenges", "budget", "timeline"]
LEAD_FIELDS: tuple[LeadField, ...] = (
    "business_type", "needs", "challenges", "budget", "timeline"
)
QUALIFICATION_FIELDS: tuple[LeadField, ...] = (
    "business_type", "needs", "budget", "timeline"
)


class Message(TypedDict):
    role: Literal["user", "assistant"]
    content: str


class InferenceInput(TypedDict):
    message: str
    history: list[Message]
    lead_data: dict[LeadField, str | None]


class InferenceOutput(TypedDict):
    reply: str
    lead_data: dict[LeadField, str | None]
    is_qualified: bool


def empty_lead_data() -> dict[LeadField, str | None]:
    """Return all supported lead fields initialized to null."""
    return {field: None for field in LEAD_FIELDS}


def validate_input(message: object, history: object, lead_data: object) -> InferenceInput:
    """Validate public inputs and normalize missing lead fields."""
    if not isinstance(message, str) or not message.strip():
        raise ValueError("message must be a non-empty string")
    if not isinstance(history, list):
        raise TypeError("history must be a list of role/content objects")
    normalized_history: list[Message] = []
    for index, item in enumerate(history):
        if not isinstance(item, dict):
            raise TypeError(f"history[{index}] must be an object")
        role, content = item.get("role"), item.get("content")
        if role not in ("user", "assistant") or not isinstance(content, str):
            raise ValueError(f"history[{index}] requires role user/assistant and string content")
        normalized_history.append({"role": role, "content": content})
    if not isinstance(lead_data, dict):
        raise TypeError("lead_data must be an object")
    normalized_lead = empty_lead_data()
    for field in LEAD_FIELDS:
        value = lead_data.get(field)
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f"lead_data.{field} must be a non-empty string or null")
        normalized_lead[field] = value.strip() if isinstance(value, str) else None
    return {"message": message.strip(), "history": normalized_history, "lead_data": normalized_lead}


def merge_lead_data(
    existing: dict[LeadField, str | None], updates: object
) -> dict[LeadField, str | None]:
    """Merge valid non-empty updates, preserving prior values and ignoring nulls."""
    merged = {field: existing.get(field) for field in LEAD_FIELDS}
    if not isinstance(updates, dict):
        return merged
    for field in LEAD_FIELDS:
        value = updates.get(field)
        if isinstance(value, str) and value.strip():
            merged[field] = value.strip()
    return merged


def is_qualified(lead_data: dict[LeadField, str | None]) -> bool:
    """Qualification requires business type, needs, budget, and timeline."""
    return all(isinstance(lead_data.get(field), str) and bool(lead_data[field].strip())
               for field in QUALIFICATION_FIELDS)


def make_output(reply: str, lead_data: dict[LeadField, str | None]) -> InferenceOutput:
    """Create the stable public inference response."""
    return {"reply": reply, "lead_data": lead_data, "is_qualified": is_qualified(lead_data)}
