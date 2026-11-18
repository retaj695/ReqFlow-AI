
import json
from pathlib import Path

from src.llm.information_extractor import InformationExtractor


test_cases = [
    {
        "name": "Test 1 - Normal English Input",
        "category": "Normal",
        "message": """
        I want a library management system.
        Users can log in.
        Administrators can manage books.
        """
    },
    {
        "name": "Test 2 - Normal Arabic Input",
        "category": "Normal",
        "message": """
        أبغى تطبيق لحجز المواعيد.
        المستخدم يقدر يسجل الدخول ويحجز موعد.
        """
    },
    {
        "name": "Test 3 - Challenging Input",
        "category": "Challenging",
        "message": """
        I want to build an online shopping system.
        Customers can create accounts, browse products,
        add products to their shopping cart, and place orders.
        Administrators can manage products and track orders.
        The system must respond within two seconds.
        It must support Arabic and English.
        """
    },
    {
        "name": "Test 4 - Ambiguous and Incomplete Input",
        "category": "Ambiguous",
        "message": """
        I want an application for my business.
        It should help customers.
        """
    },
    {
        "name": "Test 5 - Unsupported Request",
        "category": "Unsupported",
        "message": """
        What is the weather today?
        """
    }
]


def is_api_unavailable(error):
    message = str(error).lower()

    api_errors = [
        "429",
        "resource exhausted",
        "quota exceeded",
        "503",
        "service unavailable",
        "high demand"
    ]

    return any(code in message for code in api_errors)


extractor = InformationExtractor(prompt_type="improved")

evaluation_results = []

for test in test_cases:

    print("\n" + "=" * 60)
    print(test["name"])
    print("=" * 60)

    test_result = {
        "test_name": test["name"],
        "category": test["category"],
        "input": test["message"],
        "status": "failed",
        "requirement_data": None,
        "correction": None,
        "error": None
    }

    try:
        requirement_data, correction = extractor.extract_requirements(
            user_message=test["message"],
            current_data=test.get("previous_data")
        )

        test_result["status"] = "completed"
        test_result["requirement_data"] = requirement_data
        test_result["correction"] = correction

        print("\nRequirement Data:\n")
        print(json.dumps(
            requirement_data,
            indent=4,
            ensure_ascii=False
        ))

        print("\nCorrection:\n")
        print(json.dumps(
            correction,
            indent=4,
            ensure_ascii=False
        ))

    except Exception as error:

        test_result["error"] = str(error)

        if is_api_unavailable(error):
            test_result["status"] = "api_unavailable"
            print(f"\nAPI unavailable: {error}")
        else:
            test_result["status"] = "failed"
            print(f"\nTest failed: {error}")

    evaluation_results.append(test_result)


output_path = Path("evaluation_results.json")

output_path.write_text(
    json.dumps(
        evaluation_results,
        indent=4,
        ensure_ascii=False
    ),
    encoding="utf-8"
)


print("\n" + "=" * 60)
print("EVALUATION SUMMARY")
print("=" * 60)

completed = sum(
    result["status"] == "completed"
    for result in evaluation_results
)

failed = sum(
    result["status"] == "failed"
    for result in evaluation_results
)

api_unavailable = sum(
    result["status"] == "api_unavailable"
    for result in evaluation_results
)

for result in evaluation_results:
    print(
        f'{result["test_name"]}: {result["status"]}'
    )

print("\nTotal Tests:", len(evaluation_results))
print("Completed:", completed)
print("Failed:", failed)
print("API Unavailable:", api_unavailable)

print("\nResults saved to:")
print(output_path.resolve())
