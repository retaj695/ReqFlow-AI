

from schemas import RequirementData
from categorizer import categorize_requirements, get_requirements_summary


data = RequirementData(
    project_overview={
        "name": "Library System",
        "description": "A system for managing libraries"
    },

    functional_requirements=[
        {
            "id": "FR-01",
            "description": "The user can log in",
            "priority": "High",
            "source": "client"
        }
    ],

    non_functional_requirements=[
        {
            "id": "NFR-01",
            "description": "The system should respond within 2 seconds",
            "priority": "High",
            "source": "client"
        }
    ],

    technical_constraints=[
        {
            "id": "TC-01",
            "description": "The system must use Python",
            "source": "client"
        }
    ]
)


result = categorize_requirements(data)
summary = get_requirements_summary(data)


print("Test - Requirements Categorization")

if (
    len(result["functional_requirements"]) == 1
    and len(result["non_functional_requirements"]) == 1
):
    print("PASS")
else:
    print("FAIL")


print("\nRequirements Summary:")
print(summary)


print("\nTest - Technical Constraint Schema")

if data.technical_constraints[0].id == "TC-01":
    print("PASS")
else:
    print("FAIL")
