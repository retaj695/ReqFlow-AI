"""
Conversation Manager for ReqFlow AI.

This module manages the conversation flow,
updates the conversation state, handles corrections,
and determines whether the required information
has been collected.
"""

from src.conversation.state_manager import (
    create_initial_state,
    update_state
)

from src.conversation.missing_fields import get_missing_fields

from src.conversation.correction_handler import handle_correction

from src.llm.information_extractor import InformationExtractor


class ConversationManager:
    """
    Manage the conversation flow and conversation state.
    """

    def __init__(self):
        """
        Initialize a new conversation.
        """
        self.state = create_initial_state()
        self.extractor = InformationExtractor()

    def get_state(self):
        """
        Return the current conversation state.

        Returns:
            dict: Current conversation state.
        """
        return self.state

    def process_message(self, user_message):
        """
        Process a new user message and update the conversation state.

        The message is first sent to the information extractor.
        The extracted information is then used to update the
        current state. Corrections are handled separately.

        Args:
            user_message (str): New message from the client.

        Returns:
            dict: Conversation result containing the current state,
            missing fields, and completion status.
        """

        if not isinstance(user_message, str) or not user_message.strip():
            raise ValueError("User message cannot be empty.")

        # Extract information from the new client message
        project_data, correction = self.extractor.extract_requirements(
            user_message,
            self.state
        )

        # Update the conversation state with extracted information
        update_state(
            self.state,
            project_data
        )

        # Handle any correction detected in the message
        if correction.get("action") != "none":
            handle_correction(
                self.state,
                {"correction": correction}
            )

        # Recalculate missing required information
        missing_fields = get_missing_fields(
            self.state
        )

        # Keep missing fields updated in the state
        self.state["missing_fields"] = missing_fields

        # Determine whether all required information has been collected
        is_complete = len(missing_fields) == 0

        return {
            "state": self.state,
            "missing_fields": missing_fields,
            "is_complete": is_complete
        }

    def reset(self):
        """
        Reset the conversation to a new empty state.

        Returns:
            dict: New empty conversation state.
        """
        self.state = create_initial_state()
        return self.state