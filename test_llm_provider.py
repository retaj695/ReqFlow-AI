import os
from types import SimpleNamespace
from unittest.mock import Mock, patch

from src.llm.llm_provider import LLMProvider


class TemporaryAPIError(Exception):
    status_code = 503


# Simulate Groq failure
groq_client = Mock()

groq_client.chat.completions.create.side_effect = (
    TemporaryAPIError("Service unavailable")
)


# Simulate successful OpenRouter response
openrouter_client = Mock()

openrouter_client.chat.completions.create.return_value = (
    SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content="Mock response from OpenRouter"
                )
            )
        ]
    )
)


def test_provider_fallback():

    with patch.dict(os.environ, {
        "GEMINI_API_KEY": "",
        "GROQ_API_KEY": "fake_groq_key",
        "OPENROUTER_API_KEY": "fake_openrouter_key"
    }):

        with patch(
            "src.llm.llm_provider.OpenAI",
            side_effect=[groq_client, openrouter_client]
        ):

            with patch("src.llm.llm_provider.time.sleep"):

                provider = LLMProvider(max_retries=2)

                result = provider.generate_response(
                    "Extract software requirements."
                )

                assert result == "Mock response from OpenRouter"
                assert groq_client.chat.completions.create.call_count == 2
                assert openrouter_client.chat.completions.create.call_count == 1
                print("PASS: Groq failure was simulated.")
                print("PASS: System switched to OpenRouter.")
                print("PASS: OpenRouter response received.")

    print("\nALL PROVIDER FALLBACK TESTS PASSED!")


if __name__ == "__main__":
    test_provider_fallback()