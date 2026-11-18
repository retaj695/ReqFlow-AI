
from pydantic import ValidationError

from src.schemas import RequirementData, Correction


# Valid project data
sample_data = {
    "project_overview": {
        "name": "Library Management System",
        "description": "A system to manage library books."
    },
    "stakeholders": [
        {
            "name": "Administrator",
            "role": "Manages books."
        }
    ],
    "functional_requirements": [
        {
            "id": "FR-01",
            "description": "Users can log in.",
            "priority": "High",
            "source": "client",
            "confirmation_status": "confirmed"
        }
    ],
    "non_functional_requirements": [],
    "technical_constraints": [
        {
            "id": "TC-01",
            "description": "The system must use PostgreSQL.",
            "source": "client",
            "confirmation_status": "confirmed"
        }
    ],
    "missing_fields": [],
    "open_questions": []
}


# Valid correction
sample_correction = {
    "action": "update",
    "requirement_type": "technical_constraint",
    "requirement_id": "TC-01",
    "description": "The system must use MySQL.",
    "needs_clarification": False,
    "clarification_question": ""
}


test_cases = [

    (
        "Valid RequirementData",
        lambda: RequirementData.model_validate(sample_data),
        True
    ),

    (
        "Valid Correction",
        lambda: Correction.model_validate(sample_correction),
        True
    ),

    (
        "Invalid Priority",
        lambda: RequirementData.model_validate({
            **sample_data,
            "functional_requirements": [{
                "id": "FR-01",
                "description": "Users can log in.",
                "priority": "Urgent",
                "source": "client"
            }]
        }),
        False
    ),

    (
        "Invalid Requirement Source",
        lambda: RequirementData.model_validate({
            **sample_data,
            "functional_requirements": [{
                "id": "FR-01",
                "description": "Users can log in.",
                "priority": "High",
                "source": "unknown"
            }]
        }),
        False
    ),

    (
        "Invalid Confirmation Status",
        lambda: RequirementData.model_validate({
            **sample_data,
            "functional_requirements": [{
                "id": "FR-01",
                "description": "Users can log in.",
                "source": "client",
                "confirmation_status": "approved"
            }]
        }),
        False
    ),

    (
        "Missing Requirement ID",
        lambda: RequirementData.model_validate({
            **sample_data,
            "functional_requirements": [{
                "description": "Users can log in.",
                "source": "client"
            }]
        }),
        False
    ),

    (
        "Invalid Correction Action",
        lambda: Correction.model_validate({
            **sample_correction,
            "action": "modify"
        }),
        False
    ),

    (
        "Invalid Correction Requirement Type",
        lambda: Correction.model_validate({
            **sample_correction,
            "requirement_type": "unsupported"
        }),
        False
    ),

    (
        "Default Values Test",
        lambda: RequirementData.model_validate({
            "functional_requirements": [{
                "id": "FR-01",
                "description": "Users can log in.",
                "source": "client"
            }]
        }),
        True
    ),

    (
        "Empty Correction Defaults",
        lambda: Correction.model_validate({}),
        True
    )
]


passed = 0
failed = 0


for name, test_function, should_pass in test_cases:

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    try:
        result = test_function()

        if should_pass:
            print("PASS: Schema validation succeeded.")
            passed += 1
        else:
            print("FAIL: Invalid data was accepted.")
            failed += 1

    except ValidationError as error:

        if not should_pass:
            print("PASS: Invalid data was rejected.")
            print("Reason:", error.errors()[0]["msg"])
            passed += 1
        else:
            print("FAIL:", error)
            failed += 1


print("\n" + "=" * 60)
print("SCHEMA VALIDATION SUMMARY")
print("=" * 60)

print(f"Total Tests: {len(test_cases)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if failed == 0:
    print("\nALL SCHEMA TESTS PASSED!")
else:
    print("\nSOME SCHEMA TESTS FAILED.")


# Verify Technical Constraint ID
validated_data = RequirementData.model_validate(sample_data)

print("\nTechnical Constraint ID:")
print(validated_data.technical_constraints[0].id)
