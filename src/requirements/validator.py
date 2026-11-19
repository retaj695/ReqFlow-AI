
from src.requirements.schemas import RequirementData

def validate_requirement_data(data: RequirementData):
    """
    Validate the project requirements data.
    Returns a list of validation errors.
    """

    errors = []

    # Check project name
    if not data.project_overview.name.strip():
        errors.append("Project name is required.")

    # Check project description
    if not data.project_overview.description.strip():
        errors.append("Project description is required.")

    # Check stakeholders
    if not data.stakeholders:
        errors.append("At least one stakeholder is required.")

    for stakeholder in data.stakeholders:
        if not stakeholder.name.strip():
            errors.append("Stakeholder name cannot be empty.")

    # Check functional requirements
    if not data.functional_requirements:
        errors.append("At least one functional requirement is required.")

    for requirement in data.functional_requirements:
        if not requirement.id.strip():
            errors.append("Functional requirement ID is required.")

        if not requirement.description.strip():
            errors.append(
                f"Functional requirement {requirement.id} has no description."
            )

    # Check non-functional requirements
    if not data.non_functional_requirements:
        errors.append("At least one non-functional requirement is required.")

    for requirement in data.non_functional_requirements:
        if not requirement.id.strip():
            errors.append("Non-functional requirement ID is required.")

        if not requirement.description.strip():
            errors.append(
                f"Non-functional requirement {requirement.id} has no description."
            )

    # Check technical constraints
    if not data.technical_constraints:
        errors.append("At least one technical constraint is required.")

    for constraint in data.technical_constraints:
        if not constraint.id.strip():
            errors.append("Technical constraint ID is required.")

        if not constraint.description.strip():
            errors.append(
                f"Technical constraint {constraint.id} has no description."
            )

    # AI suggestions must not be treated as confirmed requirements
    all_requirements = (
        data.functional_requirements
        + data.non_functional_requirements
    )

    for requirement in all_requirements:
        if (
            requirement.source == "ai_suggestion"
            and requirement.confirmation_status == "confirmed"
        ):
            errors.append(
                f"AI suggestion {requirement.id} cannot be confirmed "
                "without client approval."
            )

    # Check AI suggestions in technical constraints
    for constraint in data.technical_constraints:
        if (
            constraint.source == "ai_suggestion"
            and constraint.confirmation_status == "confirmed"
        ):
            errors.append(
                "AI suggested technical constraints cannot be "
                "confirmed without client approval."
            )

    return errors


def get_confirmed_requirements(data: RequirementData):
    """
    Return only requirements confirmed by the client.
    """

    all_requirements = (
        data.functional_requirements
        + data.non_functional_requirements
    )

    return [
        requirement
        for requirement in all_requirements
        if (
            requirement.source == "client"
            and requirement.confirmation_status == "confirmed"
        )
    ]
