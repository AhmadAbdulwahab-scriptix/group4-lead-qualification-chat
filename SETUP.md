# Run the backend on your computer (Windows)

## You need
- Git
- Python 3.11
- For the real model: internet and a few GB of free disk space (the model is about 2.49 GB)

## 1. Get the code
```powershell
git clone <REPOSITORY-URL>
cd <REPOSITORY-FOLDER>
git checkout features/backend
```

## 2. Create the environment
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```
If PowerShell blocks the activate script, run this first, then activate again:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## 3. Install packages
Install llama.cpp first. Version 0.3.36 avoids a crash (`0xc000001d`) on CPUs without AVX-512.
```powershell
pip install llama-cpp-python==0.3.36 --only-binary=llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
pip install -r requirements-dev.txt
```

## 4. Create your settings file
```powershell
Copy-Item .env.example .env
```
Choose one mode in `.env`:

**Test mode** (default, no model download). Good for building a frontend. Replies are fake.
```
LLM_BACKEND=stub
```

**Real model.** Leave `MODEL_PATH` empty to download automatically on the first chat message.
```
LLM_BACKEND=llama_cpp
MODEL_PATH=
```
Already have the `.gguf` file? Set `MODEL_PATH=C:/full/path/to/Phi-4-mini-instruct-Q4_K_M.gguf`.

## 5. Start the server
```powershell
uvicorn app:app --host 127.0.0.1 --port 8000 --reload
```
Open http://127.0.0.1:8000/docs. In real-model mode the first reply is slow (download and loading).

## 6. Use the API
`POST /api/v1/chat`

First message:
```json
{"message": "Hello, I need a website"}
```
Next messages, with the `conversation_id` from the reply:
```json
{"message": "My name is Ada", "conversation_id": "ID-FROM-THE-REPLY"}
```
When `finished` is `true`, start a new chat by leaving the ID out.

## Do not push
`.env`, `.venv/`, `data/` or any `.gguf` file.
