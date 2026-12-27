from lead_agent.config import Settings
from lead_agent.model.contract import ModelBackend


def build_backend(settings: Settings) -> ModelBackend:
    """Create only the selected backend; heavy llama.cpp imports stay lazy."""
    if settings.llm_backend == "stub":
        from lead_agent.model.stub_backend import StubBackend
        return StubBackend()
    from lead_agent.model.llama_cpp_backend import LlamaCppBackend
    return LlamaCppBackend(settings)
