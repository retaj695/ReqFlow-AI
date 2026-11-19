from src.requirements.schemas import RequirementData
from src.requirements.validator import validate_requirement_data


def generate_srs(data: RequirementData) -> str:
    """
    Generate a structured SRS document
    using confirmed client requirements only.
    """

    # Validate data before generating SRS
    errors = validate_requirement_data(data)

    if errors:
        raise ValueError(
            "Cannot generate SRS:\n" + "\n".join(errors)
        )

    overview = data.project_overview

    # Include only confirmed client requirements
    functional = [
        req for req in data.functional_requirements
        if req.source == "client"
        and req.confirmation_status == "confirmed"
    ]

    non_functional = [
        req for req in data.non_functional_requirements
        if req.source == "client"
        and req.confirmation_status == "confirmed"
    ]

    constraints = [
        item for item in data.technical_constraints
        if item.source == "client"
        and item.confirmation_status == "confirmed"
    ]

    # Build SRS document
    srs = f"""# Software Requirements Specification (SRS)

## 1. Project Overview

**Project Name:** {overview.name}

**Description:** {overview.description}

## 2. Stakeholders
"""

    for stakeholder in data.stakeholders:
        srs += f"- {stakeholder.name}: {stakeholder.role}\n"

    srs += "\n## 3. Functional Requirements\n"

    for req in functional:
        srs += (
            f"- **{req.id}**: {req.description} "
            f"(Priority: {req.priority})\n"
        )

    srs += "\n## 4. Non-Functional Requirements\n"

    for req in non_functional:
        srs += (
            f"- **{req.id}**: {req.description} "
            f"(Priority: {req.priority})\n"
        )

    srs += "\n## 5. Technical Constraints\n"

    for constraint in constraints:
         srs += f"- **{constraint.id}**: {constraint.description}\n"

    srs += "\n## 6. Missing Information\n"

    for field in data.missing_fields:
        srs += f"- {field}\n"

    srs += "\n## 7. Open Questions\n"

    for question in data.open_questions:
        srs += f"- {question}\n"

    return srs
