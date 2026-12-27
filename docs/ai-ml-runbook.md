# AI/ML runbook: Phi-4-mini-instruct with llama.cpp

## Model artifact

- Original model: https://huggingface.co/microsoft/Phi-4-mini-instruct
- GGUF distribution: https://huggingface.co/unsloth/Phi-4-mini-instruct-GGUF
- File: `Phi-4-mini-instruct-Q4_K_M.gguf` (about 2.49 GB)
- This is a third-party GGUF conversion/quantization of Microsoft's model.

The backend downloads the GGUF from Hugging Face on first model use unless `MODEL_PATH` points to a local file. Never commit model weights to Git.

## Windows setup

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Set the following in `.env` to load the actual model:

```text
LLM_BACKEND=llama_cpp
HF_GGUF_REPO_ID=unsloth/Phi-4-mini-instruct-GGUF
HF_GGUF_FILENAME=Phi-4-mini-instruct-Q4_K_M.gguf
```

Then call `agent.warm_up()` or make the first inference through `LeadAgent.respond(...)`. The first use downloads the GGUF and loads it into RAM. Ensure enough disk space and memory. Tune `LLM_CPU_THREADS` and context settings for the host machine.

If `llama-cpp-python` installation fails on Windows, install the required C++ build tools or use a compatible prebuilt wheel for your Python version and CPU. Tests with `LLM_BACKEND=stub` do not require model weights or a model download.

## Runtime architecture

This is a backend-only Python project. It has no frontend, web framework, HTTP API, or standalone `llama-server`. The `LlamaCppBackend` embeds llama.cpp through `llama-cpp-python`, downloads/loads the configured GGUF, and calls `create_chat_completion` in-process. A separate application may import `create_agent()` and call `LeadAgent.respond(history, user_text)`.

## Validation before claiming deployment readiness

Run the unit tests, then test the real GGUF on the intended host. Record successful model loading, cold-start time, RAM use, generation speed, and repeated-request stability. The automated tests mock model loading and do not prove that the real model runs on every target machine.
