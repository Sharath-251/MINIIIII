from abc import ABC, abstractmethod
import os


class LLMAdapter(ABC):
    """Swappable LLM adapter interface.

    WARNING: Production deployments MUST use self-hosted inference (e.g., Ollama / vLLM)
    so sensitive medical report data never leaves controlled infrastructure.
    """

    @abstractmethod
    async def generate_json(self, prompt: str) -> str:
        """Send a prompt and return raw text/JSON from the model."""


def get_llm_adapter() -> LLMAdapter:
    """Factory returning the configured LLM provider."""
    provider = os.getenv("LLM_PROVIDER", "gemini").lower()
    if provider == "ollama":
        from app.services.llm_ollama import OllamaAdapter

        return OllamaAdapter()
    from app.services.llm_gemini import GeminiAdapter

    return GeminiAdapter()
