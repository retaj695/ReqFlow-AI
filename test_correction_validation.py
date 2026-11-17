
import json

from src.llm.information_extractor import InformationExtractor


extractor = InformationExtractor.__new__(InformationExtractor)


valid_correction = {
    "action": "update",
    "requirement_type": "functional",
    "requirement_id": "FR-01",
    "description": "Users must log in using email verification.",
    "needs_clarification": False,
    "clarification_question": ""
}

unclear_correction = {
    "action": "update",
    "requirement_type": "functional",
    "requirement_id": None,
    "description": "",
    "needs_clarification": True,
    "clarification_question": "Which requirement would you like to update?"
}

invalid_correction = {
    "action": "update",
    "requirement_type": "functional",
    "requirement_id": None,
    "description": "Updated requirement.",
    "needs_clarification": False,
    "clarification_question": ""
}


test_cases = [
    ("Valid correction", valid_correction, True),
    ("Unclear correction", unclear_correction, True),
    ("Invalid correction", invalid_correction, False)
]


for name, correction, should_pass in test_cases:
    print("\n" + "=" * 50)
    print(name)

    try:
        extractor._validate_correction(correction)

        if should_pass:
            print("PASSED: Correction is valid.")
        else:
            print("FAILED: Invalid correction was accepted.")

    except ValueError as error:
        if not should_pass:
            print("PASSED: Invalid correction was rejected.")
            print("Reason:", error)
        else:
            print("FAILED:", error)
