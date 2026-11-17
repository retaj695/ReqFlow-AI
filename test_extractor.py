
import json

from src.llm.information_extractor import InformationExtractor


extractor = InformationExtractor(prompt_type="improved")

message = """
I want to build a library management system.
The system should allow users to log in.
The administrator will manage the library.
The system must respond within two seconds.
"""

try:
    result = extractor.extract_requirements(message)

    print("\nGemini extraction result:\n")
    print(json.dumps(result, indent=4, ensure_ascii=False))

except Exception as error:
    print(f"\nTest failed: {error}")
