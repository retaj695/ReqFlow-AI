"""
State Manager for ReqFlow AI.

This module is responsible for storing and updating
the information collected during the conversation.
"""


def create_initial_state():
    """
    Create the initial conversation state.

    Returns:
        dict: Empty state following the shared JSON data contract.
    """
    return {
        "project_overview": {
            "name": "",
            "description": ""
        },
        "stakeholders": [],
        "functional_requirements": [],
        "non_functional_requirements": [],
        "technical_constraints": [],
        "missing_fields": [],
        "open_questions": []
    }


def update_state(state, new_data):
    """
    Update the current conversation state with newly extracted data.

    Existing information is preserved unless new_data provides
    a new value for the same field.

    Args:
        state (dict): Current conversation state.
        new_data (dict): Newly extracted information.

    Returns:
        dict: Updated conversation state.
    """

    if not isinstance(state, dict):
        raise TypeError("state must be a dictionary")

    if not isinstance(new_data, dict):
        raise TypeError("new_data must be a dictionary")

    for key, value in new_data.items():

        # Handle project overview separately
        if key == "project_overview":
            if not isinstance(value, dict):
                continue

            if "name" in value and value["name"]:
                state["project_overview"]["name"] = value["name"]

            if "description" in value and value["description"]:
                state["project_overview"]["description"] = value["description"]

        # Handle list-based fields
        elif key in [
            "stakeholders",
            "functional_requirements",
            "non_functional_requirements",
            "technical_constraints",
            "missing_fields",
            "open_questions"
        ]:
            if isinstance(value, list):
                state[key] = value

    return state


def get_state(state):
    """
    Return the current conversation state.

    Args:
        state (dict): Current conversation state.

    Returns:
        dict: Current state.
    """
    return state


def reset_state():
    """
    Reset the conversation state.

    Returns:
        dict: A new empty conversation state.
    """
    return create_initial_state()