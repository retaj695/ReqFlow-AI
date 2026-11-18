"""
State Manager for ReqFlow AI.

This module is responsible for storing and updating
the information collected during the conversation.
"""


def create_initial_state():
    """
    Create the initial conversation state using
    the shared JSON data contract.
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
    Update the current conversation state with newly
    extracted information.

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

    # Update Project Overview
    if "project_overview" in new_data:
        project_overview = new_data["project_overview"]

        if isinstance(project_overview, dict):

            if project_overview.get("name"):
                state["project_overview"]["name"] = (
                    project_overview["name"]
                )

            if project_overview.get("description"):
                state["project_overview"]["description"] = (
                    project_overview["description"]
                )

    # Update Stakeholders
    if "stakeholders" in new_data:
        if isinstance(new_data["stakeholders"], list):
            state["stakeholders"] = new_data["stakeholders"]

    # Update Functional Requirements
    if "functional_requirements" in new_data:
        if isinstance(new_data["functional_requirements"], list):
            state["functional_requirements"] = (
                new_data["functional_requirements"]
            )

    # Update Non-Functional Requirements
    if "non_functional_requirements" in new_data:
        if isinstance(new_data["non_functional_requirements"], list):
            state["non_functional_requirements"] = (
                new_data["non_functional_requirements"]
            )

    # Update Technical Constraints
    if "technical_constraints" in new_data:
        if isinstance(new_data["technical_constraints"], list):
            state["technical_constraints"] = (
                new_data["technical_constraints"]
            )

    # Update Missing Fields
    if "missing_fields" in new_data:
        if isinstance(new_data["missing_fields"], list):
            state["missing_fields"] = new_data["missing_fields"]

    # Update Open Questions
    if "open_questions" in new_data:
        if isinstance(new_data["open_questions"], list):
            state["open_questions"] = new_data["open_questions"]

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
    Create a new empty conversation state.

    Returns:
        dict: Empty conversation state.
    """
    return create_initial_state()