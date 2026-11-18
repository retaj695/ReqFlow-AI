
from schemas import RequirementData, Correction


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

    technical_constraints=[
        {
            "id": "TC-01",
            "description": "The system must use Python",
            "source": "client",
            "confirmation_status": "confirmed"
        }
    ]
)


# Create Correction separately
correction = Correction(
    action="update",
    requirement_type="functional",
    requirement_id="FR-01",
    description="Users must log in using email verification.",
    needs_clarification=False,
    clarification_question=""
)


# Convert Correction to the format expected by Correction Handler
correction_data = {
    "correction": correction.model_dump()
}


print(data.model_dump_json(indent=4))


print("\n--- Test Results ---")

# Test 1: Correction Action
if correction.action == "update":
    print("Test 1 - Correction Action: PASS")
else:
    print("Test 1 - Correction Action: FAIL")


# Test 2: Requirement ID
if correction.requirement_id == "FR-01":
    print("Test 2 - Requirement ID: PASS")
else:
    print("Test 2 - Requirement ID: FAIL")


# Test 3: Correction Description
if correction.description:
    print("Test 3 - Correction Description: PASS")
else:
    print("Test 3 - Correction Description: FAIL")


# Test 4: Correction Data Format
if (
    "correction" in correction_data
    and correction_data["correction"]["action"] == "update"
):
    print("Test 4 - Correction Data Format: PASS")
else:
    print("Test 4 - Correction Data Format: FAIL")


# Test 5: Correction Requirement Type
if correction_data["correction"]["requirement_type"] == "functional":
    print("Test 5 - Correction Requirement Type: PASS")
else:
    print("Test 5 - Correction Requirement Type: FAIL")

