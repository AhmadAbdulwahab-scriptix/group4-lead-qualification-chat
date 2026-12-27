# Group 4 Lead Qualification Chat

Pre-sales lead qualification using Microsoft's `microsoft/Phi-4-mini-instruct` model.
The prompt and inference modules are independent of the Gradio UI so the interface
developer can call a small, stable Python API.

## Architecture

- `prompts/system_prompt.py` contains the system instructions and response shape.
- `inference/contract.py` validates calls, merges lead fields, and determines qualification.
- `inference/model.py` loads the tokenizer/model once per process and performs chat inference.
- `test/test_inference.py` exercises the contract and parser using a mocked model.
- The repository currently has no Gradio application; this contribution leaves UI work
  to the interface owner.

## Prompt and conversation behavior

The system prompt asks for business type, need, challenge, budget, and timeline. It
passes the current lead data alongside the latest customer turn and prior chat history.
The model must return JSON with `reply` and sparse `lead_updates`. Updates must be facts
from the latest user message; empty or null model values never erase saved information.
Phi-4's official tokenizer chat template is applied through
`tokenizer.apply_chat_template(..., add_generation_prompt=True)`.

## Inference contract

Call `inference.model.infer(message, history, lead_data)`. `history` contains prior
turns only, in chronological order, with `role` set to `user` or `assistant`.

```json
{
  "message": "We are a small retailer and need a POS system. Budget is $2,000.",
  "history": [],
  "lead_data": {
    "business_type": null,
    "needs": null,
    "challenges": null,
    "budget": null,
    "timeline": null
  }
}
```

The output is:

```json
{
  "reply": "Thanks. When are you hoping to implement it?",
  "lead_data": {
    "business_type": "small retailer",
    "needs": "POS system",
    "challenges": null,
    "budget": "$2,000",
    "timeline": null
  },
  "is_qualified": false
}
```

`is_qualified` is computed by Python and is true only when business type, needs,
budget, and timeline are all non-empty. Challenges are collected but are not a
qualification gate. `infer` returns a dictionary; `get_reply` provides the equivalent
`(reply, lead_data, is_qualified)` tuple for a Gradio callback.

Invalid top-level inputs raise `ValueError` or `TypeError`. Malformed/empty model JSON
returns a short recovery reply while preserving all current lead data. Unsupported
fields and malformed updates are ignored. Runtime validation cannot prove that the
model's extracted facts are truthful; the prompt constrains extraction to user-provided
details and the model response should still be reviewed in product use.

## Setup and tests

Use Python 3.10+ (Hugging Face ZeroGPU currently supports 3.10.13 or 3.12.12).

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install -r requirement.txt
python -m unittest discover -s test -v
```

Unit tests do not download model files or need a GPU. Set `PHI_DEVICE=cpu` for a
regular CPU model run (not recommended on a 7.8 GB laptop); use `PHI_DEVICE=cuda` on
a CUDA host, or leave `PHI_DEVICE=auto` for automatic CUDA/CPU selection. Optional
configuration: `PHI_MODEL_ID` and `PHI_MAX_NEW_TOKENS`.

## Hugging Face Spaces

Use a Gradio Space on persistent GPU hardware with enough VRAM for the 3.8B model in
FP16 plus runtime overhead (plan for at least 12 GB, preferably 16 GB). Set
`PHI_DEVICE=cuda`; no Hugging Face token is needed for this public model. Keep model
loading lazy and process-scoped so weights are not fetched for every message. Do not
commit tokens or credentials.

ZeroGPU was reviewed, but this module uses a lazy, process-scoped loader. Current
ZeroGPU guidance says to place the model on CUDA at module startup and decorate GPU
calls with `@spaces.GPU`; moving/loading weights inside the decorated call is
discouraged. That lifecycle is a poor fit for this loader, so this repo targets a
persistent standard GPU Space and does not declare or use the `spaces.GPU` decorator.
If the group switches to ZeroGPU, redesign initialization around its startup CUDA
emulation lifecycle before selecting ZeroGPU in Space settings. On standard Spaces,
the UI callback can call `infer` directly; use a CUDA GPU Space for actual inference.

## Team integration

The Gradio developer can import `from inference.model import infer` and pass the
current textbox message, prior role/content turns, and session lead dictionary. Keep
`lead_data` in per-session state, then display `reply` and save the returned lead
dictionary. The summary owner can consume that same dictionary without changing the
model API. Model weights are downloaded by Transformers on first inference and cached
by the host environment.

## Hardware and validation limits

The local laptop described for this project has no NVIDIA GPU and about 7.8 GB RAM;
do not attempt a local full-model download/run. This change has not been deployed to
Spaces and actual Phi-4-mini inference has not been tested. A cloud GPU and deployment
permissions are required to verify end-to-end model behavior.
