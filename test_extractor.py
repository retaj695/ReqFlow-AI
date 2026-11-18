
import json

from src.llm.information_extractor import InformationExtractor
from src.schemas import RequirementData, Correction


def test_extractor():

    extractor = InformationExtractor(prompt_type="improved")

    # Test message with an explicit project name
    # message = """
    #The project name is Library Management System.

    #The system should allow users to log in.
    #The administrator will manage the library.
    #The system must respond within two seconds.
    #"""

import json

from src.llm.information_extractor import InformationExtractor
from src.schemas import RequirementData, Correction


def test_extractor():
    extractor = InformationExtractor(prompt_type="improved")

    # ==========================================
    # ENGLISH TEST CASE
    # ==========================================

    message = """
     The project name is Library Management System.
     The system should allow users to log in.
     The administrator will manage the library.
     The system must respond within two seconds.
    \ """

    # ==========================================
    # ARABIC TEST CASE
    # ==========================================

    #message = """
   # اسم المشروع هو نظام إدارة المستشفى.

   # يجب أن يتمكن المرضى من حجز المواعيد.
   # يجب أن يتمكن الأطباء من الاطلاع على مواعيدهم.
   # يجب أن يستجيب النظام خلال ثانيتين.
    #"""

    try:
        print("=" * 60)
        print("LLM INFORMATION EXTRACTION TEST")
        print("=" * 60)

        requirement_data, correction = extractor.extract_requirements(
            user_message=message
        )

        print("\nRAW EXTRACTION RESULT:\n")
        print(json.dumps(
            requirement_data,
            indent=4,
            ensure_ascii=False
        ))

        print("\nCorrection Object:\n")
        print(json.dumps(
            correction,
            indent=4,
            ensure_ascii=False
        ))

        # Validate extracted data against schemas
        validated_data = RequirementData.model_validate(
            requirement_data
        )

        validated_correction = Correction.model_validate(
            correction
        )

        print("\n" + "=" * 60)
        print("SCHEMA VALIDATION")
        print("=" * 60)

        print("PASS: RequirementData schema validation.")
        print("PASS: Correction schema validation.")

        # Check extraction output
        assert isinstance(requirement_data, dict)
        assert isinstance(correction, dict)

        assert "project_overview" in requirement_data
        assert "functional_requirements" in requirement_data
        assert "non_functional_requirements" in requirement_data
        assert "technical_constraints" in requirement_data

        print("PASS: Required extraction sections exist.")

        # Check project name test arabic and english
        assert (
            requirement_data["project_overview"]["name"]
            #== "نظام إدارة المستشفى"
            == "Library Management System"
        ), "Project name was not extracted correctly."

        print("PASS: Project name extracted correctly.")

        # Check functional requirements
        assert len(requirement_data["functional_requirements"]) >= 2, (
            "Expected at least two functional requirements."
        )

        print("PASS: Functional requirements extracted.")

        # Check non-functional requirements
        assert len(requirement_data["non_functional_requirements"]) >= 1, (
            "Expected at least one non-functional requirement."
        )

        print("PASS: Non-functional requirements extracted.")

        # Check response time requirement
        nfr_descriptions = [
            item["description"].lower()
            for item in requirement_data["non_functional_requirements"]
        ]

        assert any(
            "two seconds" in description
            or "2 seconds" in description
            for description in nfr_descriptions
        ), "Response time requirement was not extracted correctly."

        print("PASS: Response time requirement extracted correctly.")

        print("\n" + "=" * 60)
        print("ALL EXTRACTION TESTS PASSED!")
        print("=" * 60)

    except Exception as error:
        print("\nTEST FAILED:", error)
        raise


if __name__ == "__main__":
    test_extractor()