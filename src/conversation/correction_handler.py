"""
Correction Handler for ReqFlow AI.

This module handles corrections made by the client
to previously collected requirements.
"""


def handle_correction(state, correction_data):
    """
    Apply a client correction to an existing requirement.

    Args:
        state (dict): Current conversation state.
        correction_data (dict): Correction data returned by the LLM.

    Returns:
        dict: Updated conversation state.
    """

    if not isinstance(state, dict):
        raise TypeError("state must be a dictionary")

    if not isinstance(correction_data, dict):
        raise TypeError("correction_data must be a dictionary")

    correction = correction_data.get("correction", {})

    if not isinstance(correction, dict):
        raise TypeError("correction must be a dictionary")

    # Only process update actions
    if correction.get("action") != "update":
        return state

    # Do not update if clarification is required
    if correction.get("needs_clarification") is True:
        return state

    requirement_type = correction.get("requirement_type")
    requirement_id = correction.get("requirement_id")
    new_description = correction.get("description")

    if not requirement_type or not requirement_id or not new_description:
        return state

    # Determine which requirement list to update
    if requirement_type == "functional":
        requirements = state.get("functional_requirements", [])

    elif requirement_type == "non_functional":
        requirements = state.get("non_functional_requirements", [])

    elif requirement_type == "technical_constraint":
        requirements = state.get("technical_constraints", [])

    else:
        return state

    # Find the requirement using its ID
    for requirement in requirements:
        if requirement.get("id") == requirement_id:

            # Update only the description
            requirement["description"] = new_description

            # The new value is confirmed by the client
            requirement["source"] = "client"
            requirement["confirmation_status"] = "confirmed"

            break

    return state