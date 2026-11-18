
from schemas import RequirementData, Requirement, TechnicalConstraint
from validator import validate_requirement_data, get_confirmed_requirements


# Helper function to create a valid project
def create_valid_data():
    return RequirementData(
        project_overview={
            "name": "Library System",
            "description": "A system for managing libraries"
        },
        stakeholders=[
            {
                "name": "Library Admin",
                "role": "System Administrator"
            }
        ],
        functional_requirements=[
            {
                "id": "FR-01",
                "description": "User can log in",
                "priority": "High",
                "source": "client",
                "confirmation_status": "confirmed"
            }
        ],
        non_functional_requirements=[
            {
                "id": "NFR-01",
                "description": "System responds within two seconds",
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


# Test 1: Valid project
data = create_valid_data()
errors = validate_requirement_data(data)

print("Test 1 - Valid Project")
print("PASS" if not errors else f"FAIL: {errors}")


# Test 2: Empty project name
data = create_valid_data()
data.project_overview.name = ""

errors = validate_requirement_data(data)

print("\nTest 2 - Empty Project Name")
print("PASS" if "Project name is required." in errors else "FAIL")


# Test 3: Confirmed requirements
data = create_valid_data()
confirmed = get_confirmed_requirements(data)

print("\nTest 3 - Confirmed Requirements")
print("Number of confirmed requirements:", len(confirmed))
print("PASS" if len(confirmed) == 2 else "FAIL")


# Test 4: AI suggestion cannot be confirmed
data = create_valid_data()
data.functional_requirements = [
    Requirement(
        id="FR-02",
        description="The system sends notifications",
        source="ai_suggestion",
        confirmation_status="confirmed"
    )
]

errors = validate_requirement_data(data)

print("\nTest 4 - AI Suggestion Confirmation")
print("PASS" if any(
    "AI suggestion FR-02 cannot be confirmed" in error
    for error in errors
) else "FAIL")


# Test 5: AI suggested technical constraint cannot be confirmed
data = create_valid_data()
data.technical_constraints = [
    TechnicalConstraint(
        id="TC-02",
        description="The system must use Python",
        source="ai_suggestion",
        confirmation_status="confirmed"
    )
]

errors = validate_requirement_data(data)

print("\nTest 5 - AI Technical Constraint Confirmation")
print("PASS" if any(
    "AI suggested technical constraints" in error
    for error in errors
) else "FAIL")


# Test 6: Technical constraint ID is required
data = create_valid_data()
data.technical_constraints = [
    TechnicalConstraint(
        id="   ",
        description="The system must use Python",
        source="client",
        confirmation_status="confirmed"
    )
]

errors = validate_requirement_data(data)

print("\nTest 6 - Technical Constraint ID")
print("PASS" if "Technical constraint ID is required." in errors else "FAIL")


# Test 7: All required sections must be provided
data = create_valid_data()
data.stakeholders = []

errors = validate_requirement_data(data)

print("\nTest 7 - Required Sections")
print("PASS" if "At least one stakeholder is required." in errors else "FAIL")

