
import os
import time

from dotenv import load_dotenv
from google import genai
from src.llm.error_handler import GeminiErrorHandler


load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")


class GeminiClient:
    """Handles communication with the Gemini API."""

    def __init__(self):
        if not API_KEY:
            raise ValueError(
                "GEMINI_API_KEY was not found. "
                "Please check your .env file."
            )

        self.client = genai.Client(api_key=API_KEY)
        self.model_name = "gemini-3.8-flash"
        self.max_retries = 3

    def generate_response(self, prompt: str) -> str:
        """Send a prompt to Gemini with automatic retries."""

        for attempt in range(self.max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )

                if not response.text:
                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                return response.text

            except Exception as error:
                status_code = (
                    getattr(error, "code", None)
                    or getattr(error, "status_code", None)
                )

                error_message = str(error).lower()

                is_temporary = (
                    status_code in [429, 500, 502, 503, 504]
                    or any(
                        code in error_message
                        for code in [
                            "429",
                            "500",
                            "502",
                            "503",
                            "504",
                            "unavailable",
                            "high demand",
                            "resource exhausted"
                        ]
                    )
                )

                if not is_temporary:
                    user_message = GeminiErrorHandler.handle_error(error)
                    raise RuntimeError(user_message) from error

                if attempt == self.max_retries - 1:
                    user_message = GeminiErrorHandler.handle_error(error)
                    raise RuntimeError(user_message) from error

                wait_time = 2 ** (attempt + 1)

                print(
                    f"Gemini is busy. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)
