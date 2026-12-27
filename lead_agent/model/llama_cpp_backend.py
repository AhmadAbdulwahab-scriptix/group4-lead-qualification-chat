"""Lazy GGUF download and inference using llama.cpp through llama-cpp-python.

No HTTP model API is needed for this MVP: Gradio calls the Python agent, and this
backend calls the local llama.cpp runtime in-process.
"""
import logging
from pathlib import Path
from threading import Lock

from lead_agent.config import Settings
from lead_agent.model.contract import ModelUnavailableError

logger = logging.getLogger(__name__)


class LlamaCppBackend:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._model = None
        self._lock = Lock()

    def _load(self):
        if self._model is not None:
            return self._model
        with self._lock:
            if self._model is not None:
                return self._model
            try:
                model_path = self.settings.model_path.strip()
                if not model_path:
                    from huggingface_hub import hf_hub_download
                    model_path = hf_hub_download(
                        repo_id=self.settings.hf_gguf_repo_id,
                        filename=self.settings.hf_gguf_filename,
                    )
                if not Path(model_path).is_file():
                    raise FileNotFoundError(f"GGUF file not found: {model_path}")
                from llama_cpp import Llama
                self._model = Llama(
                    model_path=model_path,
                    n_ctx=self.settings.llm_context_window_tokens,
                    n_threads=max(1, self.settings.llm_cpu_threads),
                    n_batch=256,
                    verbose=False,
                )
                logger.info("Phi-4-mini-instruct GGUF loaded from %s", model_path)
                return self._model
            except Exception as exc:
                logger.exception("Could not download/load the GGUF model")
                raise ModelUnavailableError(
                    "The Phi-4-mini model could not be loaded. Check the model download, "
                    "available RAM, and llama.cpp installation."
                ) from exc

    def generate(self, messages: list[dict]) -> str:
        try:
            model = self._load()
            result = model.create_chat_completion(
                messages=messages,
                temperature=self.settings.llm_temperature,
                max_tokens=self.settings.llm_max_reply_tokens,
            )
            content = result["choices"][0]["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                raise ValueError("Model returned an empty response")
            return content.strip()
        except ModelUnavailableError:
            raise
        except Exception as exc:
            logger.exception("llama.cpp inference failed")
            raise ModelUnavailableError(
                "The model could not generate a reply. Try a shorter message or restart the app."
            ) from exc

    def warm_up(self) -> None:
        """Deliberately do nothing: download/load on first chat to avoid slow app startup."""
        return None

    def is_ready(self) -> bool:
        return self._model is not None
