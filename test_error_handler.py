
from src.llm.error_handler import GeminiErrorHandler


test_cases = [
    ("Rate Limit", Exception("429 Resource exhausted")),
    ("Server Unavailable", Exception("503 Service unavailable")),
    ("Authentication Error", Exception("401 Invalid API key")),
    ("Timeout Error", Exception("Request timed out")),
    ("Invalid Request", Exception("400 Bad request")),
    ("Unknown Error", Exception("Something went wrong"))
]


for name, error in test_cases:
    result = GeminiErrorHandler.handle_error(error)

    print("\n" + "=" * 45)
    print(name)
    print("Message:", result)
