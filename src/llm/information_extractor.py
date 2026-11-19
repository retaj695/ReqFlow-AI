import json
import re

from src.requirements.schemas import RequirementData, Correction
from src.llm.llm_provider import LLMProvider
from src.llm.prompt_manager import load_prompt



class InformationExtractor:
    """Extract and validate software requirements using multiple LLMs."""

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

    REQUIREMENT_SECTIONS = {
        "functional": "functional_requirements",
        "non_functional": "non_functional_requirements",
        "technical_constraint": "technical_constraints"
    }

    REQUIREMENT_ID_PATTERNS = {
        "functional": r"FR-\d{2,}",
        "non_functional": r"NFR-\d{2,}",
        "technical_constraint": r"TC-\d{2,}"
    }

    def __init__(self, prompt_type="improved"):
        self.llm_provider = LLMProvider()
        self.prompt_type = prompt_type

    def extract_requirements(self, user_message, current_data=None):
        """Extract requirements and return correction separately."""

        if not isinstance(user_message, str) or not user_message.strip():
            raise ValueError("User message cannot be empty.")

        if current_data is not None and not isinstance(current_data, dict):
            raise ValueError("Current project data must be a dictionary.")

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

Technical constraints must have IDs such as TC-01.
Functional requirements must have IDs such as FR-01.
Non-functional requirements must have IDs such as NFR-01.

Return the complete JSON response with the seven project sections
and a separate correction object.
"""

        response_text = self.llm_provider.generate_response(full_prompt)

        print("\nRAW LLM RESPONSE:")
        print(response_text)
        print("\nEND RAW RESPONSE\n")

        return self._parse_response(
            response_text,
            current_data=previous_data
        )

    def _parse_response(self, response_text, current_data=None):
        """Parse and validate requirements and correction separately."""

        if not isinstance(response_text, str) or not response_text.strip():
            raise ValueError("LLM returned an empty response.")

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
                f"LLM returned invalid JSON: {error}"
            ) from error

        if not isinstance(data, dict):
            raise ValueError("Response must be a JSON object.")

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

        # Separate correction from project data
        correction_data = data.pop("correction")

        # Normalize null correction text fields
        if isinstance(correction_data, dict):
            if correction_data.get("description") is None:
                correction_data["description"] = ""

            if correction_data.get("clarification_question") is None:
                correction_data["clarification_question"] = ""

        # Validate project overview
        overview = data["project_overview"]

        if not isinstance(overview, dict):
            raise ValueError("project_overview must be an object.")

        self._check_exact_fields(
            overview,
            {"name", "description"},
            "project_overview"
        )

        # Normalize null values to empty strings
        for field in ["name", "description"]:
            if overview[field] is None:
                overview[field] = ""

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

        # Validate stakeholders
        for item in data["stakeholders"]:
            if not isinstance(item, dict):
                raise ValueError(
                    "Each stakeholder item must be an object."
                )

            self._check_exact_fields(
                item,
                {"name", "role"},
                "stakeholder"
            )

            if (
                not isinstance(item["name"], str)
                or not item["name"].strip()
            ):
                raise ValueError(
                    "stakeholder.name must be a non-empty string."
                )

            if not isinstance(item["role"], str):
                raise ValueError(
                    "stakeholder.role must be a string."
                )

        # Validate functional and non-functional requirements
        requirement_fields = {
            "id",
            "description",
            "priority",
            "source",
            "confirmation_status"
        }

        requirement_sections = [
            ("functional_requirements", "functional"),
            ("non_functional_requirements", "non_functional")
        ]

        for section, requirement_type in requirement_sections:
            for item in data[section]:
                self._require_fields(
                    item,
                    requirement_fields,
                    section
                )

                self._check_exact_fields(
                    item,
                    requirement_fields,
                    section
                )

                self._validate_classification(item)

                self._validate_requirement_id(
                    item["id"],
                    requirement_type
                )

        # Validate technical constraints
        technical_fields = {
            "id",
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

            self._validate_requirement_id(
                item["id"],
                "technical_constraint"
            )

        # Validate missing fields and open questions
        for field in ["missing_fields", "open_questions"]:
            if not all(
                isinstance(value, str) and value.strip()
                for value in data[field]
            ):
                raise ValueError(
                    f"All items in {field} must be non-empty strings."
                )

        # Validate project data and correction independently
        validated_data = RequirementData.model_validate(data)

        validated_correction = self._validate_correction(
            correction_data,
            current_data=current_data
        )

        return (
            validated_data.model_dump(),
            validated_correction.model_dump()
        )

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

    def _validate_requirement_id(self, requirement_id, requirement_type):
        """Validate requirement ID format."""

        pattern = self.REQUIREMENT_ID_PATTERNS[requirement_type]

        if not re.fullmatch(pattern, requirement_id):
            expected_prefix = {
                "functional": "FR",
                "non_functional": "NFR",
                "technical_constraint": "TC"
            }[requirement_type]

            raise ValueError(
                f"{requirement_type} ID must follow "
                f"{expected_prefix}-01 format."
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

    def _get_existing_requirement_ids(self, current_data):
        """Collect existing requirement IDs from previous project data."""

        existing_ids = {
            "functional": set(),
            "non_functional": set(),
            "technical_constraint": set()
        }

        if current_data is None:
            return existing_ids

        if not isinstance(current_data, dict):
            raise ValueError("Current project data must be a dictionary.")

        for requirement_type, section in self.REQUIREMENT_SECTIONS.items():
            items = current_data.get(section, [])

            if not isinstance(items, list):
                raise ValueError(
                    f"Previous {section} must be a list."
                )

            for item in items:
                if isinstance(item, dict):
                    requirement_id = item.get("id")

                    if isinstance(requirement_id, str):
                        existing_ids[requirement_type].add(requirement_id)

        return existing_ids

    def _validate_correction(self, correction, current_data=None):
        """Validate correction as an independent object."""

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
            if (
                not isinstance(requirement_id, str)
                or not requirement_id.strip()
            ):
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

        # Validate the target ID format and existence
        if action in ["update", "delete"] and requirement_id is not None:

            if requirement_type is not None:
                pattern = self.REQUIREMENT_ID_PATTERNS[requirement_type]

                if not re.fullmatch(pattern, requirement_id):
                    raise ValueError(
                        "Correction requirement ID does not match its type."
                    )

            existing_ids = self._get_existing_requirement_ids(current_data)

            if requirement_type is not None:
                target_exists = (
                    requirement_id in existing_ids[requirement_type]
                )
            else:
                target_exists = any(
                    requirement_id in ids
                    for ids in existing_ids.values()
                )

            if not target_exists:
                raise ValueError(
                    f"Target requirement ID '{requirement_id}' "
                    "does not exist in previous project data."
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

        return Correction.model_validate(correction)