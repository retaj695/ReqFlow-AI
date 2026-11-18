
from src.llm.error_handler import GeminiErrorHandler


class MockAPIError(Exception):
    def __init__(self, message, code=None, status_code=None):
        super().__init__(message)
        self.code = code
        self.status_code = status_code


test_cases = [

    # Test 1: Rate Limit
    (
        "Rate Limit - 429",
        Exception("429 Resource exhausted"),
        "Gemini usage limit reached."
    ),

    # Test 2: Server Unavailable
    (
        "Server Unavailable - 503",
        Exception("503 Service unavailable"),
        "Gemini is temporarily unavailable."
    ),

    # Test 3: Authentication Error
    (
        "Authentication Error - 401",
        Exception("401 Invalid API key"),
        "Authentication failed."
    ),

    # Test 4: Forbidden Error
    (
        "Permission Denied - 403",
        Exception("403 Forbidden"),
        "Authentication failed."
    ),

    # Test 5: Timeout Error
    (
        "Timeout Error",
        Exception("Request timed out"),
        "The request timed out."
    ),

    # Test 6: Invalid Request
    (
        "Invalid Request - 400",
        Exception("400 Bad request"),
        "Invalid request sent to Gemini."
    ),

    # Test 7: Unknown Error
    (
        "Unknown Error",
        Exception("Something went wrong"),
        "An unexpected error occurred."
    ),

    # Test 8: Status Code Attribute
    (
        "Rate Limit Using Status Code",
        MockAPIError("Quota exceeded", status_code=429),
        "Gemini usage limit reached."
    ),

    # Test 9: Code Attribute
    (
        "Server Error Using Code",
        MockAPIError("Internal error", code=503),
        "Gemini is temporarily unavailable."
    ),

    # Test 10: Authentication Using Code
    (
        "Authentication Using Code",
        MockAPIError("Access denied", code=401),
        "Authentication failed."
    )
]


passed = 0
failed = 0


for name, error, expected_message in test_cases:

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    try:
        result = GeminiErrorHandler.handle_error(error)

        if (
            isinstance(result, str)
            and result.strip()
            and expected_message in result
        ):
            print("PASS: Correct error message returned.")
            passed += 1

        else:
            print("FAIL: Unexpected error message.")
            print("Expected:", expected_message)
            print("Actual:", result)
            failed += 1

    except Exception as error:
        print("FAIL: Unexpected exception:", error)
        failed += 1


print("\n" + "=" * 60)
print("ERROR HANDLER TEST SUMMARY")
print("=" * 60)

print(f"Total Tests: {len(test_cases)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if failed == 0:
    print("\nALL ERROR HANDLER TESTS PASSED!")
else:
    print("\nSOME ERROR HANDLER TESTS FAILED.")
