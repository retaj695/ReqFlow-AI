import os
import time

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


PROVIDERS = [
    {
        "name": "gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "key": "GEMINI_API_KEY",
        "model": os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    },
    {
        "name": "groq",
        "base_url": "https://api.groq.com/openai/v1",
        "key": "GROQ_API_KEY",
        "model": os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    },
    {
        "name": "openrouter",
        "base_url": "https://openrouter.ai/api/v1",
        "key": "OPENROUTER_API_KEY",
        "model": os.getenv(
            "OPENROUTER_MODEL",
            "meta-llama/llama-3.3-70b-instruct:free"
        )
    }
]


class LLMProvider:

    """Handles multiple LLM providers with automatic fallback."""

    def __init__(self, max_retries=3, timeout=60):
        self.max_retries = max_retries
        self.timeout = timeout

    @staticmethod
    def _is_temporary_error(error):
        status_code = (
            getattr(error, "status_code", None)
            or getattr(error, "code", None)
        )

        message = str(error).lower()

        temporary_codes = [408, 429, 500, 502, 503, 504]

        temporary_messages = [
            "timeout",
            "timed out",
            "unavailable",
            "high demand",
            "resource exhausted",
            "rate limit",
            "too many requests",
            "overloaded"
        ]

        return (
            status_code in temporary_codes
            or any(term in message for term in temporary_messages)
        )

    def generate_response(self, prompt):
        """Try providers in order and return the first successful response."""

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        last_error = None
        configured_providers = 0

        for provider in PROVIDERS:

            api_key = os.getenv(provider["key"])

            if not api_key:
                print(
                    f"[{provider['name']}] API key not configured. Skipping."
                )
                continue

            configured_providers += 1

            client = OpenAI(
                base_url=provider["base_url"],
                api_key=api_key,
                timeout=self.timeout,
                max_retries=0
            )

            for attempt in range(self.max_retries):

                try:
                    print(
                        f"Trying {provider['name']} "
                        f"(Attempt {attempt + 1}/{self.max_retries})..."
                    )

                    response = client.chat.completions.create(
                        model=provider["model"],
                        messages=[
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        temperature=0
                    )

                    content = response.choices[0].message.content

                    if not content or not content.strip():
                        raise RuntimeError(
                            f"{provider['name']} returned an empty response."
                        )

                    print(
                        f"Response received successfully from "
                        f"{provider['name']}."
                    )

                    return content

                except Exception as error:

                    last_error = error

                    print(
                        f"[{provider['name']}] "
                        f"Request failed: {error}"
                    )

                    if not self._is_temporary_error(error):
                        print(
                            f"[{provider['name']}] "
                            "Non-temporary error. Switching provider."
                        )
                        break

                    if attempt < self.max_retries - 1:

                        wait_time = 2 ** attempt

                        print(
                            f"Retrying in {wait_time} seconds..."
                        )

                        time.sleep(wait_time)

                    else:
                        print(
                            f"[{provider['name']}] "
                            "Retries exhausted. Switching provider."
                        )

        if configured_providers == 0:
            raise RuntimeError(
                "No LLM providers configured. "
                "Please add at least one API key to your .env file."
            )

        raise RuntimeError(
            f"All configured LLM providers failed. Last error: {last_error}"
        )