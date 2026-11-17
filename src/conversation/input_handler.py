"""
Input Handler for ReqFlow AI.

This module validates and prepares user input
before it is processed by the conversation manager.
"""


def validate_input(user_input):
    """
    Validate user input.

    Args:
        user_input (str): Input received from the user.

    Returns:
        bool: True if the input is valid.

    Raises:
        TypeError: If the input is not a string.
        ValueError: If the input is empty.
    """

    if not isinstance(user_input, str):
        raise TypeError("User input must be a string.")

    if not user_input.strip():
        raise ValueError("User input cannot be empty.")

    return True


def prepare_input(user_input):
    """
    Validate and prepare user input for processing.

    Args:
        user_input (str): Input received from the user.

    Returns:
        str: Cleaned user input.
    """

    validate_input(user_input)

    return user_input.strip()