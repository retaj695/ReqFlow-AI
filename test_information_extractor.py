import json

from src.llm.information_extractor import InformationExtractor


# Create an extractor without initializing GeminiClient.
# This prevents any API calls during testing.
extractor = InformationExtractor.__new__(InformationExtractor)


current_data = {
    "project_overview": {
        "name": "Task Management System",
        "description": "A system to manage tasks."
    },
    "stakeholders": [],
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
            "description": "The system must use Python.",
            "source": "client",
            "confirmation_status": "confirmed"
        }
    ],
    "missing_fields": [],
    "open_questions": []
}


def create_valid_response():
    return {
        "project_overview": {
            "name": "Task Management System",
            "description": "A system to manage tasks."
        },
        "stakeholders": [
            {
                "name": "Project Manager",
                "role": "Manager"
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
        "non_functional_requirements": [
            {
                "id": "NFR-01",
                "description": "The system must be fast.",
                "priority": "Medium",
                "source": "ai_suggestion",
                "confirmation_status": "pending_confirmation"
            }
        ],
        "technical_constraints": [
            {
                "id": "TC-01",
                "description": "The system must use Python.",
                "source": "client",
                "confirmation_status": "confirmed"
            }
        ],
        "missing_fields": [],
        "open_questions": [],
        "correction": {
            "action": "none",
            "requirement_type": None,
            "requirement_id": None,
            "description": "",
            "needs_clarification": False,
            "clarification_question": ""
        }
    }


test_cases = []


# Test 1: Valid JSON response
def test_valid_json():
    response = create_valid_response()

    result = extractor._parse_response(
        json.dumps(response),
        current_data=current_data
    )

    assert isinstance(result, tuple)
    assert len(result) == 2
    assert "functional_requirements" in result[0]
    assert result[1]["action"] == "none"


test_cases.append(
    ("Valid JSON Response", test_valid_json, True)
)


# Test 2: Valid update with an existing requirement ID
def test_valid_update():
    response = create_valid_response()

    response["correction"] = {
        "action": "update",
        "requirement_type": "functional",
        "requirement_id": "FR-01",
        "description": "Users can log in using email.",
        "needs_clarification": False,
        "clarification_question": ""
    }

    result = extractor._parse_response(
        json.dumps(response),
        current_data=current_data
    )

    assert result[1]["action"] == "update"
    assert result[1]["requirement_id"] == "FR-01"


test_cases.append(
    ("Valid Update With Existing ID", test_valid_update, True)
)


# Test 3: Update with a non-existing requirement ID
def test_unknown_requirement_id():
    response = create_valid_response()

    response["correction"] = {
        "action": "update",
        "requirement_type": "functional",
        "requirement_id": "FR-99",
        "description": "Updated requirement.",
        "needs_clarification": False,
        "clarification_question": ""
    }

    extractor._parse_response(
        json.dumps(response),
        current_data=current_data
    )


test_cases.append(
    ("Reject Non-existing Requirement ID", test_unknown_requirement_id, False)
)


# Test 4: Missing required top-level field
def test_missing_field():
    response = create_valid_response()
    del response["stakeholders"]

    extractor._parse_response(
        json.dumps(response),
        current_data=current_data
    )


test_cases.append(
    ("Reject Missing JSON Field", test_missing_field, False)
)


# Test 5: Invalid JSON
def test_invalid_json():
    extractor._parse_response(
        '{"project_overview": ',
        current_data=current_data
    )


test_cases.append(
    ("Reject Invalid JSON", test_invalid_json, False)
)


# Test 6: Invalid requirement ID format
def test_invalid_requirement_id():
    response = create_valid_response()

    response["functional_requirements"][0]["id"] = "FR-1"

    extractor._parse_response(
        json.dumps(response),
        current_data=current_data
    )


test_cases.append(
    ("Reject Invalid Requirement ID Format", test_invalid_requirement_id, False)
)


# Test 7: AI suggestion cannot be confirmed
def test_ai_suggestion_confirmed():
    response = create_valid_response()

    response["non_functional_requirements"][0][
        "confirmation_status"
    ] = "confirmed"

    extractor._parse_response(
        json.dumps(response),
        current_data=current_data
    )


test_cases.append(
    ("Reject Confirmed AI Suggestion", test_ai_suggestion_confirmed, False)
)


# Test 8: Stakeholder with an empty role is accepted
def test_empty_stakeholder_role():
    response = create_valid_response()

    response["stakeholders"] = [
        {
            "name": "Client",
            "role": ""
        }
    ]

    result = extractor._parse_response(
        json.dumps(response),
        current_data=current_data
    )

    assert result[0]["stakeholders"][0]["role"] == ""


test_cases.append(
    ("Accept Stakeholder With Empty Role", test_empty_stakeholder_role, True)
)


# Run all tests
print("=" * 60)
print("INFORMATION EXTRACTOR TESTS")
print("=" * 60)

passed = 0
failed = 0

for name, test_function, should_pass in test_cases:
    try:
        test_function()

        if should_pass:
            print(f"PASS: {name}")
            passed += 1
        else:
            print(f"FAIL: {name} - Expected ValueError but no error occurred.")
            failed += 1

    except ValueError as error:
        if not should_pass:
            print(f"PASS: {name} (Correctly rejected)")
            passed += 1
        else:
            print(f"FAIL: {name} - {error}")
            failed += 1

    except Exception as error:
        print(f"FAIL: {name} - Unexpected error: {error}")
        failed += 1


print("\n" + "=" * 60)
print("TEST SUMMARY")
print("=" * 60)
print(f"Total Tests: {len(test_cases)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

if failed == 0:
    print("\nALL INFORMATION EXTRACTOR TESTS PASSED!")
else:
    print("\nSOME TESTS FAILED. REVIEW THE ERRORS ABOVE.")