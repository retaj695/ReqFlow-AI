
from schemas import RequirementData
from validator import validate_requirement_data, get_confirmed_requirements


# Test 1: Valid project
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
    ]
)

errors = validate_requirement_data(data)

print("Test 1 - Valid Project")
print("PASS" if not errors else f"FAIL: {errors}")


# Test 2: Empty project name
data.project_overview.name = ""

errors = validate_requirement_data(data)

print("\nTest 2 - Empty Project Name")
print("PASS" if errors else "FAIL")


# Test 3: Confirmed requirements
confirmed = get_confirmed_requirements(data)

print("\nTest 3 - Confirmed Requirements")
print("Number of confirmed requirements:", len(confirmed))


# Test 4: AI suggestion cannot be confirmed
data = RequirementData(
    project_overview={
        "name": "Library System",
        "description": "A system for managing libraries"
    },
    functional_requirements=[
        {
            "id": "FR-02",
            "description": "The system sends notifications",
            "source": "ai_suggestion",
            "confirmation_status": "confirmed"
        }
    ]
)

errors = validate_requirement_data(data)

print("\nTest 4 - AI Suggestion Confirmation")
print("PASS" if errors else "FAIL")


# Test 5: AI suggested technical constraint cannot be confirmed
data = RequirementData(
    project_overview={
        "name": "Library System",
        "description": "A system for managing libraries"
    },
    technical_constraints=[
        {
            "description": "The system must use Python",
            "source": "ai_suggestion",
            "confirmation_status": "confirmed"
        }
    ]
)

errors = validate_requirement_data(data)

print("\nTest 5 - AI Technical Constraint Confirmation")
print("PASS" if errors else "FAIL")

