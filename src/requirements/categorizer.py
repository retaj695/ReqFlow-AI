
from src.requirements.schemas import RequirementData

def categorize_requirements(data: RequirementData):
    """
    Organize project requirements into
    functional and non-functional categories.
    """

    result = {
        "functional_requirements": [],
        "non_functional_requirements": []
    }

    # Add functional requirements
    for requirement in data.functional_requirements:
        result["functional_requirements"].append(
            requirement.model_dump()
        )

    # Add non-functional requirements
    for requirement in data.non_functional_requirements:
        result["non_functional_requirements"].append(
            requirement.model_dump()
        )

    return result


def get_requirements_summary(data: RequirementData):
    """
    Count functional and non-functional requirements.
    """

    return {
        "functional_count": len(data.functional_requirements),
        "non_functional_count": len(data.non_functional_requirements),
        "total_count": (
            len(data.functional_requirements)
            + len(data.non_functional_requirements)
        )
    }
