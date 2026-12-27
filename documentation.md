# Phi-4-mini Lead Qualification Backend

A headless Python HTTP backend for the SWE4206 lead-qualification project. **FastAPI** provides the backend API; Microsoft's Phi-4-mini-instruct runs locally through **llama.cpp** using `llama-cpp-python`.

There is no frontend. The frontend/client team can call this API.

## Architecture

```text
Frontend / external client
  -> app.py (FastAPI server)
      -> POST /api/v1/chat
          -> LeadAgent (conversation orchestration)
              -> LlamaCppBackend (llama-cpp-python)
                  -> Hugging Face GGUF download (first use)
                  -> llama.cpp model inference
              -> lead extraction, validation and deterministic scoring
              -> structured lead / handoff summary
```

`app.py` is the backend entry point, analogous to a Node.js `server.js`. The LLM is loaded in-process; there is no separate `llama-server` process.

## Model

- Model: [Microsoft Phi-4-mini-instruct](https://huggingface.co/microsoft/Phi-4-mini-instruct)
- GGUF repository: [unsloth/Phi-4-mini-instruct-GGUF](https://huggingface.co/unsloth/Phi-4-mini-instruct-GGUF)
- File: `Phi-4-mini-instruct-Q4_K_M.gguf` (about 2.49 GB)
- Runtime: llama.cpp via `llama-cpp-python`
- Model download and loading are lazy: first chat request downloads the GGUF if needed and loads it into RAM. Set `MODEL_PATH` to use a local GGUF instead.

## Run on Windows

```powershell
py -3.11 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

For model inference, edit `.env` and set `LLM_BACKEND=llama_cpp`. The default `stub` backend allows API development and tests without downloading the model.

Start the API:

```powershell
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

API documentation is available at `http://localhost:8000/docs` while the server is running.

## Endpoints

- `GET /health` — process health check.
- `GET /ready` — reports whether the model has loaded; `model_loaded` is false until first inference.
- `POST /api/v1/chat` — send a message; saved history is added automatically.

Example request:

```json
{
  "message": "I need a website for my business and my budget is around $2,000."
}
```

Example response shape:

```json
{
  "conversation_id": "3f0c2a9e-...",
  "reply": "Thanks for sharing that. What is your name?",
  "finished": false,
  "summary": null
}
```

The response includes a `conversation_id`. Send it back with the next message to continue the same chat:

```json
{
  "message": "My name is Ada.",
  "conversation_id": "paste-the-id-here"
}
```

The backend saves chats and finished leads in SQLite (`data/leads.db`, change with `DATABASE_PATH`). When qualification is complete, `summary` contains the structured lead summary and the chat is closed; leave out `conversation_id` to start a new one.

- `GET /api/v1/conversations/{conversation_id}` — saved messages and lead summary.
- `GET /api/v1/leads` — all saved leads and handoffs, for the dashboard.

These endpoints have no authentication: run on `127.0.0.1` and do not expose them publicly.

## Tests

```powershell
pytest
flake8 app.py lead_agent tests scripts
```

Tests mock the model runtime; they do not download model weights. Actual GGUF loading, inference speed, and deployment resource requirements must be verified on the target machine.

## Key files

- `app.py` — FastAPI server and HTTP routes.
- `lead_agent/agent.py` — lead conversation orchestration.
- `lead_agent/model/llama_cpp_backend.py` — GGUF download, model loading and inference.
- `lead_agent/leads/` — extraction, validation, scoring and summaries.
- `lead_agent/config.py` — environment configuration.
- `tests/` — automated tests.

Do not commit `.env`, secrets, or model binaries (`.gguf`, `.safetensors`, `.bin`, `.pt`).
