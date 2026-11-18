
from src.llm.gemini_client import GeminiClient


print("Testing Gemini API connection...")

try:
    gemini = GeminiClient()

    response = gemini.generate_response(
        "Reply with exactly this text: Gemini connection successful!"
    )

    print("\nConnection successful!")
    print("Gemini response:")
    print(response)

except Exception as error:
    print("\nConnection failed.")
    print("Error:", error)
