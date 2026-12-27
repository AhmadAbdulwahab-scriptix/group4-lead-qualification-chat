# Inference contract

Calling code uses `LeadAgent.respond(history, user_text)`. The agent calls the model backend contract:

- `generate(messages) -> str`
- `warm_up() -> None`
- `is_ready() -> bool`

The production backend is `LlamaCppBackend`. It downloads the configured GGUF from Hugging Face Hub at first use (unless `MODEL_PATH` points to an existing local file), loads it through `llama-cpp-python`, and calls `create_chat_completion`. The `stub` backend is only for tests and development without model weights.

This repository is backend and AI/ML logic only. HTTP routes are in `app.py`; 