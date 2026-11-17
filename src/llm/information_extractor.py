
import json
import re
from src.schemas import RequirementData
from src.llm.gemini_client import GeminiClient
from src.llm.prompt_manager import load_prompt


class InformationExtractor:
    """Extract and validate software requirements using Gemini."""

    REQUIRED_FIELDS = {
        "project_overview",
        "stakeholders",
        "functional_requirements",
        "non_functional_requirements",
        "technical_constraints",
        "missing_fields",
        "open_questions",
        "correction"
    }

    VALID_PRIORITIES = ["High", "Medium", "Low"]

    VALID_SOURCES = ["client", "ai_suggestion"]

    VALID_STATUSES = [
        "confirmed",
        "pending_confirmation"
    ]

    VALID_CORRECTION_ACTIONS = [
        "update",
        "delete",
        "add",
        "none"
    ]

    VALID_REQUIREMENT_TYPES = [
        "functional",
        "non_functional",
        "technical_constraint"
    ]

    def __init__(self, prompt_type="improved"):
        self.gemini = GeminiClient()
        self.prompt_type = prompt_type

    def extract_requirements(self, user_message, current_data=None):
        """Extract requirements and detect requested corrections."""

        if not isinstance(user_message, str) or not user_message.strip():
            raise ValueError("User message cannot be empty.")

        system_prompt = load_prompt(self.prompt_type)

        previous_data = current_data or {}

        full_prompt = f"""
{system_prompt}

PREVIOUS PROJECT DATA:
{json.dumps(previous_data, ensure_ascii=False, indent=2)}

NEW CLIENT MESSAGE:
{user_message}

Analyze the new message together with previous project data.

Preserve existing information.
Update only information affected by the new message.
Do not invent client requirements.
Do not mark AI suggestions as client-confirmed.

Detect whether the client requests an update, deletion,
or addition of a requirement.

Identify the target requirement ID using previous project data.
Never guess a requirement ID.
If the target is unclear, request clarification.

Return the complete JSON object, including the correction object.
"""

        response_text = self.gemini.generate_response(full_prompt)

        return self._parse_response(response_text)

    def _parse_response(self, response_text):
        """Parse and validate Gemini's JSON response."""

        if not isinstance(response_text, str) or not response_text.strip():
            raise ValueError("Gemini returned an empty response.")

        cleaned_response = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            response_text.strip(),
            flags=re.IGNORECASE
        ).strip()

        try:
            data = json.loads(cleaned_response)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"Gemini returned invalid JSON: {error}"
            ) from error

        if not isinstance(data, dict):
            raise ValueError("Response must be a JSON object.")

        # Validate main JSON structure
        missing_fields = self.REQUIRED_FIELDS - data.keys()

        if missing_fields:
            raise ValueError(
                f"Missing JSON fields: {missing_fields}"
            )

        extra_fields = data.keys() - self.REQUIRED_FIELDS

        if extra_fields:
            raise ValueError(
                f"Unexpected JSON fields: {extra_fields}"
            )

        # Project Overview
        overview = data["project_overview"]

        if not isinstance(overview, dict):
            raise ValueError("project_overview must be an object.")

        self._check_exact_fields(
            overview,
            {"name", "description"},
            "project_overview"
        )

        for field in ["name", "description"]:
            if not isinstance(overview[field], str):
                raise ValueError(
                    f"project_overview.{field} must be a string."
                )

        # Validate list sections
        list_fields = self.REQUIRED_FIELDS - {
            "project_overview",
            "correction"
        }

        for field in list_fields:
            if not isinstance(data[field], list):
                raise ValueError(f"{field} must be a list.")

        # Stakeholders
        for item in data["stakeholders"]:
            self._require_fields(
                item,
                {"name", "role"},
                "stakeholder"
            )

            self._check_exact_fields(
                item,
                {"name", "role"},
                "stakeholder"
            )

        # Functional and Non-Functional Requirements
        for section in [
            "functional_requirements",
            "non_functional_requirements"
        ]:
            required = {
                "id",
                "description",
                "priority",
                "source",
                "confirmation_status"
            }

            for item in data[section]:
                self._require_fields(item, required, section)
                self._check_exact_fields(item, required, section)
                self._validate_classification(item)

        # Technical Constraints
        technical_fields = {
            "description",
            "source",
            "confirmation_status"
        }

        for item in data["technical_constraints"]:
            self._require_fields(
                item,
                technical_fields,
                "technical constraint"
            )

            self._check_exact_fields(
                item,
                technical_fields,
                "technical constraint"
            )

            self._validate_classification(item)

        # Missing Fields and Open Questions
        for field in ["missing_fields", "open_questions"]:
            if not all(
                isinstance(value, str) and value.strip()
                for value in data[field]
            ):
                raise ValueError(
                    f"All items in {field} must be non-empty strings."
                )


        # Correction object
        self._validate_correction(data["correction"])

        validated_data = RequirementData.model_validate(data)

        return validated_data.model_dump()

    @staticmethod
    def _require_fields(item, fields, section):
        """Check required fields and their data types."""


        if not isinstance(item, dict):
            raise ValueError(
                f"Each {section} item must be an object."
            )

        for field in fields:
            if field not in item:
                raise ValueError(
                    f"{section} is missing required field: {field}"
                )

            if not isinstance(item[field], str):
                raise ValueError(
                    f"{section}.{field} must be a string."
                )

            if not item[field].strip():
                raise ValueError(
                    f"{section}.{field} cannot be empty."
                )

    @staticmethod
    def _check_exact_fields(item, expected_fields, section):
        """Reject unexpected or missing fields."""

        extra_fields = item.keys() - expected_fields

        if extra_fields:
            raise ValueError(
                f"{section} contains unexpected fields: {extra_fields}"
            )

        missing_fields = expected_fields - item.keys()

        if missing_fields:
            raise ValueError(
                f"{section} is missing fields: {missing_fields}"
            )

    def _validate_classification(self, item):
        """Validate requirement classification values."""

        if "priority" in item:
            if item["priority"] not in self.VALID_PRIORITIES:
                raise ValueError("Invalid priority value.")

        if item["source"] not in self.VALID_SOURCES:
            raise ValueError("Invalid source value.")

        if item["confirmation_status"] not in self.VALID_STATUSES:
            raise ValueError("Invalid confirmation status.")

        if (
            item["source"] == "ai_suggestion"
            and item["confirmation_status"] == "confirmed"
        ):
            raise ValueError(
                "AI suggestions cannot be confirmed without client approval."
            )

    def _validate_correction(self, correction):
        """Validate the correction object."""

        if not isinstance(correction, dict):
            raise ValueError("correction must be an object.")

        required_fields = {
            "action",
            "requirement_type",
            "requirement_id",
            "description",
            "needs_clarification",
            "clarification_question"
        }

        self._check_exact_fields(
            correction,
            required_fields,
            "correction"
        )

        action = correction["action"]
        requirement_type = correction["requirement_type"]
        requirement_id = correction["requirement_id"]
        description = correction["description"]
        needs_clarification = correction["needs_clarification"]
        clarification_question = correction["clarification_question"]

        if action not in self.VALID_CORRECTION_ACTIONS:
            raise ValueError("Invalid correction action.")

        if (
            requirement_type is not None
            and requirement_type not in self.VALID_REQUIREMENT_TYPES
        ):
            raise ValueError("Invalid requirement type.")

        if requirement_id is not None:
            if not isinstance(requirement_id, str) or not requirement_id.strip():
                raise ValueError("Invalid requirement ID.")

        if not isinstance(description, str):
            raise ValueError("Correction description must be a string.")

        if not isinstance(needs_clarification, bool):
            raise ValueError("needs_clarification must be a boolean.")

        if not isinstance(clarification_question, str):
            raise ValueError("clarification_question must be a string.")

        if needs_clarification and not clarification_question.strip():
            raise ValueError(
                "A clarification question is required when clarification is needed."
            )

        if action in ["update", "delete"] and requirement_id is None:
            if not needs_clarification:
                raise ValueError(
                    "A target requirement ID is required for this action."
                )

        if (
            action == "update"
            and not needs_clarification
            and not description.strip()
        ):
            raise ValueError(
                "An updated description is required."
            )

        if action == "add":
            if not description.strip():
                raise ValueError(
                    "A description is required when adding a requirement."
                )

            if requirement_type is None:
                raise ValueError(
                    "A requirement type is required when adding a requirement."
                )

        if action == "none":
            if requirement_id is not None:
                raise ValueError(
                    "A requirement ID must be null when action is none."
                )

            if requirement_type is not None:
                raise ValueError(
                    "Requirement type must be null when action is none."
                )

            if needs_clarification:
                raise ValueError(
                    "Action none cannot require clarification."
                )
