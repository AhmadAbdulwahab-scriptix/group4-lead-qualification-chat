from pydantic import ValidationError
import pytest
from lead_agent.config import Settings
from lead_agent.model.contract import ModelUnavailableError
from lead_agent.model.factory import build_backend
from lead_agent.model.stub_backend import StubBackend


def test_factory_defaults_to_stub_and_can_select_llama_cpp():
    assert isinstance(build_backend(Settings(_env_file=None)), StubBackend)
    backend = build_backend(Settings(_env_file=None, llm_backend="llama_cpp"))
    assert type(backend).__name__ == "LlamaCppBackend"
    assert backend.is_ready() is False


def test_unknown_backend_is_rejected():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, llm_backend="transformers")


def test_llama_backend_download_and_chat_are_lazy(monkeypatch, tmp_path):
    import sys
    import types
    model_file = tmp_path / "tiny.gguf"
    model_file.write_bytes(b"test")
    calls = {}

    class FakeLlama:
        def __init__(self, **kwargs):
            calls["init"] = kwargs

        def create_chat_completion(self, **kwargs):
            calls["chat"] = kwargs
            return {"choices": [{"message": {"content": "Hello from Phi"}}]}
    fake_hub = types.ModuleType("huggingface_hub")
    fake_hub.hf_hub_download = lambda **kwargs: str(model_file)
    fake_llama = types.ModuleType("llama_cpp")
    fake_llama.Llama = FakeLlama
    monkeypatch.setitem(sys.modules, "huggingface_hub", fake_hub)
    monkeypatch.setitem(sys.modules, "llama_cpp", fake_llama)
    from lead_agent.model.llama_cpp_backend import LlamaCppBackend
    settings = Settings(_env_file=None, llm_backend="llama_cpp")
    backend = LlamaCppBackend(settings)
    assert backend.is_ready() is False
    assert backend.generate([{"role": "user", "content": "Hi"}]) == "Hello from Phi"
    assert backend.is_ready() is True
    assert calls["init"]["model_path"] == str(model_file)
    assert calls["chat"]["messages"][0]["content"] == "Hi"


def test_load_error_is_reported_as_model_unavailable(monkeypatch):
    import sys
    import types
    fake_hub = types.ModuleType("huggingface_hub")
    fake_hub.hf_hub_download = lambda **kwargs: (_ for _ in ()).throw(RuntimeError("offline"))
    monkeypatch.setitem(sys.modules, "huggingface_hub", fake_hub)
    from lead_agent.model.llama_cpp_backend import LlamaCppBackend
    backend = LlamaCppBackend(Settings(_env_file=None, llm_backend="llama_cpp"))
    with pytest.raises(ModelUnavailableError):
        backend.generate([{"role": "user", "content": "Hi"}])
