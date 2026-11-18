from src.llm.llm_provider import LLMProvider


class GeminiClient:
    """Handles communication with multiple LLM providers."""

    def __init__(self):
        self.provider = LLMProvider(
            max_retries=3,
            timeout=60
        )

    def generate_response(self, prompt: str) -> str:
        """Generate a response using automatic provider fallback."""

        return self.provider.generate_response(prompt)