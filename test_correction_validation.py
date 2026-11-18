
from src.llm.information_extractor import InformationExtractor


extractor = InformationExtractor.__new__(InformationExtractor)


# Previous project data used to verify existing requirement IDs
current_data = {
    "functional_requirements": [
        {
            "id": "FR-01",
            "description": "Users must log in using email.",
            "priority": "High",
            "source": "client",
            "confirmation_status": "confirmed"
        }
    ],
    "non_functional_requirements": [
        {
            "id": "NFR-01",
            "description": "The system must support 1000 concurrent users.",
            "priority": "Medium",
            "source": "client",
            "confirmation_status": "confirmed"
        }
    ],
    "technical_constraints": [
        {
            "id": "TC-01",
            "description": "The system must use PostgreSQL.",
            "source": "client",
            "confirmation_status": "confirmed"
        }
    ]
}


test_cases = [

    # Test 1: Valid Functional Requirement Update
    (
        "Valid Functional Update",
        {
            "action": "update",
            "requirement_type": "functional",
            "requirement_id": "FR-01",
            "description": "Users must log in using email verification.",
            "needs_clarification": False,
            "clarification_question": ""
        },
        True
    ),

    # Test 2: Valid Technical Constraint Update
    (
        "Valid Technical Constraint Update",
        {
            "action": "update",
            "requirement_type": "technical_constraint",
            "requirement_id": "TC-01",
            "description": "The system must use MySQL.",
            "needs_clarification": False,
            "clarification_question": ""
        },
        True
    ),

    # Test 3: Update Requiring Clarification
    (
        "Unclear Update",
        {
            "action": "update",
            "requirement_type": "functional",
            "requirement_id": None,
            "description": "",
            "needs_clarification": True,
            "clarification_question": "Which requirement would you like to update?"
        },
        True
    ),

    # Test 4: Invalid Update Without ID or Clarification
    (
        "Invalid Update Without ID",
        {
            "action": "update",
            "requirement_type": "functional",
            "requirement_id": None,
            "description": "Updated requirement.",
            "needs_clarification": False,
            "clarification_question": ""
        },
        False
    ),

    # Test 5: Valid Add Requirement
    (
        "Valid Add NFR",
        {
            "action": "add",
            "requirement_type": "non_functional",
            "requirement_id": None,
            "description": "The system must support 1000 concurrent users.",
            "needs_clarification": False,
            "clarification_question": ""
        },
        True
    ),

    # Test 6: Valid Delete Requirement
    (
        "Valid Delete Requirement",
        {
            "action": "delete",
            "requirement_type": "functional",
            "requirement_id": "FR-01",
            "description": "Remove the login requirement.",
            "needs_clarification": False,
            "clarification_question": ""
        },
        True
    ),

    # Test 7: No Correction Requested
    (
        "No Correction",
        {
            "action": "none",
            "requirement_type": None,
            "requirement_id": None,
            "description": "",
            "needs_clarification": False,
            "clarification_question": ""
        },
        True
    ),

    # Test 8: Invalid None Action With ID
    (
        "Invalid None With Requirement ID",
        {
            "action": "none",
            "requirement_type": None,
            "requirement_id": "FR-01",
            "description": "",
            "needs_clarification": False,
            "clarification_question": ""
        },
        False
    ),

    # Test 9: Invalid Correction Action
    (
        "Invalid Action",
        {
            "action": "modify",
            "requirement_type": "functional",
            "requirement_id": "FR-01",
            "description": "Updated requirement.",
            "needs_clarification": False,
            "clarification_question": ""
        },
        False
    ),

    # Test 10: Invalid Requirement Type
    (
        "Invalid Requirement Type",
        {
            "action": "add",
            "requirement_type": "unsupported",
            "requirement_id": None,
            "description": "Add a new requirement.",
            "needs_clarification": False,
            "clarification_question": ""
        },
        False
    ),

    # Test 11: Non-existing Requirement ID
    (
        "Invalid Non-existing Requirement ID",
        {
            "action": "update",
            "requirement_type": "functional",
            "requirement_id": "FR-99",
            "description": "Updated requirement.",
            "needs_clarification": False,
            "clarification_question": ""
        },
        False
    )
]


passed = 0
failed = 0


for name, correction, should_pass in test_cases:

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    try:
        extractor._validate_correction(
            correction,
            current_data=current_data
        )

        if should_pass:
            print("PASS: Correction is valid.")
            passed += 1
        else:
            print("FAIL: Invalid correction was accepted.")
            failed += 1

    except (ValueError, TypeError) as error:

        if not should_pass:
            print("PASS: Invalid correction was rejected.")
            print("Reason:", error)
            passed += 1
        else:
            print("FAIL:", error)
            failed += 1


print("\n" + "=" * 60)
print("CORRECTION VALIDATION SUMMARY")
print("=" * 60)

print(f"Total Tests: {len(test_cases)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if failed == 0:
    print("\nALL CORRECTION TESTS PASSED!")
else:
    print("\nSOME CORRECTION TESTS FAILED.")
