"""Reusable Phi-4-mini loader and inference adapter.

Weights are loaded lazily once per process. Set PHI_DEVICE to cpu, cuda, or auto.
For Spaces, use a persistent standard GPU Space; see README for ZeroGPU notes.
"""

from __future__ import annotations

import json
import os
import re
import threading
from contextlib import nullcontext
from typing import Any

from inference.contract import (
    LEAD_FIELDS, InferenceOutput, LeadField, make_output, merge_lead_data,
    validate_input,
)
from prompts.system_prompt import SYSTEM_PROMPT

MODEL_ID = os.getenv("PHI_MODEL_ID", "microsoft/Phi-4-mini-instruct")
MAX_NEW_TOKENS = int(os.getenv("PHI_MAX_NEW_TOKENS", "220"))
_model: Any | None = None
_tokenizer: Any | None = None
_load_lock = threading.Lock()


def _load_model() -> tuple[Any, Any]:
    """Load tokenizer and model once; imports heavyweight dependencies on demand."""
    global _model, _tokenizer
    if _model is not None and _tokenizer is not None:
        return _model, _tokenizer
    with _load_lock:
        if _model is None or _tokenizer is None:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer

            device_setting = os.getenv("PHI_DEVICE", "auto").lower()
            if device_setting not in {"auto", "cpu", "cuda"}:
                raise ValueError("PHI_DEVICE must be auto, cpu, or cuda")
            if device_setting == "cuda" and not torch.cuda.is_available():
                raise RuntimeError("PHI_DEVICE=cuda but CUDA is unavailable")
            device = "cuda" if device_setting == "cuda" or (
                device_setting == "auto" and torch.cuda.is_available()
            ) else "cpu"
            _tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True)
            _model = AutoModelForCausalLM.from_pretrained(
                MODEL_ID,
                torch_dtype=torch.float16 if device == "cuda" else torch.float32,
                low_cpu_mem_usage=True,
                trust_remote_code=True,
            ).to(device)
            _model.eval()
    return _model, _tokenizer


def extract_json(text: str) -> dict[str, Any] | None:
    """Extract the first valid JSON object from raw or fenced model text."""
    if not isinstance(text, str) or not text.strip():
        return None
    stripped = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", text.strip(), flags=re.I)
    decoder = json.JSONDecoder()
    for index, char in enumerate(stripped):
        if char == "{":
            try:
                value, _ = decoder.raw_decode(stripped[index:])
            except json.JSONDecodeError:
                continue
            if isinstance(value, dict):
                return value
    return None


def _validated_updates(value: object) -> dict[LeadField, str | None]:
    """Filter model-generated data to supported, clearly typed values."""
    result: dict[LeadField, str | None] = {field: None for field in LEAD_FIELDS}
    if isinstance(value, dict):
        for field in LEAD_FIELDS:
            candidate = value.get(field)
            if isinstance(candidate, str) and candidate.strip():
                result[field] = candidate.strip()
    return result


def infer(message: str, history: list[dict[str, str]],
          lead_data: dict[str, str | None]) -> InferenceOutput:
    """Run one customer turn and return {reply, lead_data, is_qualified}."""
    request = validate_input(message, history, lead_data)
    model, tokenizer = _load_model()
    messages: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(request["history"])
    context = "Current lead data (do not repeat or overwrite with null): " + json.dumps(
        request["lead_data"], ensure_ascii=False
    )
    messages.append({"role": "user", "content": context + "\nLatest customer message: " + request["message"]})
    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(prompt, return_tensors="pt")
    device = next(model.parameters()).device
    inputs = {key: tensor.to(device) for key, tensor in inputs.items()}
    try:
        import torch
        inference_context = torch.inference_mode()
    except ImportError:
        # Allows fully mocked adapter tests to run without installing model dependencies.
        inference_context = nullcontext()
    with inference_context:
        generated = model.generate(
            **inputs,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=False,
            repetition_penalty=1.05,
            pad_token_id=tokenizer.eos_token_id,
        )
    new_tokens = generated[0, inputs["input_ids"].shape[-1]:]
    raw = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
    parsed = extract_json(raw)
    if parsed is None:
        return make_output("Sorry, I missed that. Could you tell me a little about your business needs?",
                           request["lead_data"])
    reply = parsed.get("reply")
    if not isinstance(reply, str) or not reply.strip():
        reply = "Thanks for sharing. What is the most important business need you would like help with?"
    updates = _validated_updates(parsed.get("lead_updates"))
    merged = merge_lead_data(request["lead_data"], updates)
    return make_output(reply.strip(), merged)


def get_reply(message: str, history: list[dict[str, str]],
              lead_data: dict[str, str | None]) -> tuple[str, dict[str, str | None], bool]:
    """Convenience adapter for Gradio callbacks expecting a tuple."""
    result = infer(message, history, lead_data)
    return result["reply"], result["lead_data"], result["is_qualified"]
