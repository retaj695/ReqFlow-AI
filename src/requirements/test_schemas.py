
from schemas import RequirementData


data = RequirementData(
    project_overview={
        "name": "Library System",
        "description": "A system for managing libraries"
    },

    functional_requirements=[
        {
            "id": "FR-01",
            "description": "User can log in",
            "priority": "High",
            "source": "client",
            "confirmation_status": "confirmed"
        }
    ],

    correction={
        "action": "update",
        "requirement_type": "functional",
        "requirement_id": "FR-01",
        "description": "Users must log in using email verification.",
        "needs_clarification": False,
        "clarification_question": ""
    }
)


print(data.model_dump_json(indent=4))


# Test correction data
print("\n--- Test Results ---")

if data.correction.action == "update":
    print("Test 1 - Correction Action: PASS")
else:
    print("Test 1 - Correction Action: FAIL")

if data.correction.requirement_id == "FR-01":
    print("Test 2 - Requirement ID: PASS")
else:
    print("Test 2 - Requirement ID: FAIL")

if data.correction.description:
    print("Test 3 - Correction Description: PASS")
else:
    print("Test 3 - Correction Description: FAIL")

