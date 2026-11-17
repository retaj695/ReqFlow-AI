
from src.schemas import RequirementData
from src.llm.information_extractor import InformationExtractor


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
    "technical_constraints": [],
    "missing_fields": [],
    "open_questions": [],
    "correction": {
        "action": "update",
        "requirement_type": "functional",
        "requirement_id": "FR-01",
        "description": "Users log in using email verification.",
        "needs_clarification": False,
        "clarification_question": ""
    }
}

extractor = InformationExtractor.__new__(InformationExtractor)

try:
    parsed_data = extractor._parse_response(
        __import__("json").dumps(sample_data)
    )

    validated_data = RequirementData.model_validate(parsed_data)

    print("Information Extractor Validation: PASS")
    print("Pydantic Schema Validation: PASS")
    print("\nAll fields are compatible!")

except Exception as error:
    print("Validation FAILED:")
    print(error)
