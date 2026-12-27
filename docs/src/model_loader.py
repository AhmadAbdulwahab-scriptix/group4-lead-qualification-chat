import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    BitsAndBytesConfig,
)


MODEL_ID = "microsoft/Phi-4-mini-instruct"

_tokenizer = None
_model = None


def load_model():
    """Load Phi-4-mini once and reuse it."""

    global _tokenizer, _model

    if _model is not None:
        return _tokenizer, _model

    if not torch.cuda.is_available():
        raise RuntimeError(
            "A CUDA-enabled GPU is required for 4-bit loading."
        )

    _tokenizer = AutoTokenizer.from_pretrained(
        MODEL_ID,
        trust_remote_code=False,
    )

    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )

    _model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=quantization_config,
        device_map="auto",
        dtype=torch.float16,
        attn_implementation="eager",
        trust_remote_code=False,
    )

    _model.eval()

    return _tokenizer, _model


def generate_response(message, system_prompt=None):
    """Generate a response to a customer's message."""

    tokenizer, model = load_model()

    if system_prompt is None:
        system_prompt = (
            "You are a pre-sales lead qualification assistant. "
            "Ask about customer needs, budget and timeline. "
            "Ask exactly one question at a time."
        )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": message},
    ]

    inputs = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_tensors="pt",
        return_dict=True,
    )

    inputs = {
        key: value.to(model.device)
        for key, value in inputs.items()
    }

    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=100,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
        )

    response = tokenizer.decode(
        outputs[0][inputs["input_ids"].shape[-1]:],
        skip_special_tokens=True,
    )

    return response.strip()
