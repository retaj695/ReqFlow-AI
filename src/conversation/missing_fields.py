"""
Missing Fields Handler for ReqFlow AI.

This module checks the conversation state and identifies
the required information that has not been collected yet.
"""

def get_missing_fields(state):
    """
    Check the current conversation state and return
    the required information that is still missing.

    Args:
        state (dict): Current conversation state.

    Returns:
        list: List of missing required fields.
    """

    if not isinstance(state, dict):
        raise TypeError("state must be a dictionary")

    missing_fields = []

    # Project Overview
    project_overview = state.get("project_overview", {})

    if not project_overview.get("name"):
        missing_fields.append("Project name")

    if not project_overview.get("description"):
        missing_fields.append("Project description")

    # Stakeholders
    if not state.get("stakeholders"):
        missing_fields.append("Stakeholders")

    # Functional Requirements
    if not state.get("functional_requirements"):
        missing_fields.append("Functional requirements")

    # Non-Functional Requirements
    if not state.get("non_functional_requirements"):
        missing_fields.append("Non-functional requirements")

    # Technical Constraints
    if not state.get("technical_constraints"):
        missing_fields.append("Technical constraints")

    return missing_fields