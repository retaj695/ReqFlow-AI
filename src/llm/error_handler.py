
class GeminiErrorHandler:
    """Handles errors returned during Gemini API requests."""

    @staticmethod
    def handle_error(error):
        """Convert technical errors into user-friendly messages."""

        error_message = str(error).lower()

        status_code = (
            getattr(error, "code", None)
            or getattr(error, "status_code", None)
        )

        # API usage limits
        if status_code == 429 or any(
            code in error_message
            for code in ["429", "resource exhausted"]
        ):
            return (
                "Gemini usage limit reached. "
                "Please try again later."
            )

        # Temporary server errors
        if status_code in [500, 502, 503, 504] or any(
            code in error_message
            for code in [
                "500",
                "502",
                "503",
                "504",
                "unavailable",
                "high demand",
                "internal server error"
            ]
        ):
            return (
                "Gemini is temporarily unavailable. "
                "Please try again later."
            )

        # Authentication errors
        if status_code in [401, 403] or any(
            code in error_message
            for code in ["401", "403", "api key", "unauthorized"]
        ):
            return (
                "Authentication failed. "
                "Please check the Gemini API key."
            )

        # Timeout errors
        if any(
            word in error_message
            for word in ["timeout", "timed out"]
        ):
            return (
                "The request timed out. "
                "Please try again."
            )

        # Invalid request
        if status_code == 400 or "400" in error_message:
            return (
                "Invalid request sent to Gemini. "
                "Please check the request data."
            )

        return (
            "An unexpected error occurred. "
            "Please try again later."
        )
