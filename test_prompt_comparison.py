
import json
from pathlib import Path

from src.llm.information_extractor import InformationExtractor


test_cases = [
    {
        "name": "Test 1 - Normal Input",
        "message": """
        I want to build a library management system.
        Users should be able to log in.
        Administrators should manage books.
        The system must respond within two seconds.
        """
    },
    {
        "name": "Test 2 - Incomplete Input",
        "message": """
        I need an application for my business.
        Customers should be able to create accounts.
        """
    }
]


all_results = []

for test in test_cases:
    print("\n" + "=" * 60)
    print(test["name"])
    print("=" * 60)

    test_results = {
        "test_name": test["name"],
        "input": test["message"],
        "initial": None,
        "improved": None
    }

    for prompt_type in ["initial", "improved"]:
        print(f"\n--- {prompt_type.upper()} PROMPT ---")

        try:
            extractor = InformationExtractor(
                prompt_type=prompt_type
            )

            result = extractor.extract_requirements(
                user_message=test["message"]
            )

            test_results[prompt_type] = result

            print(json.dumps(
                result,
                indent=4,
                ensure_ascii=False
            ))

        except Exception as error:
            test_results[prompt_type] = {
                "error": str(error)
            }

            print(f"Test failed: {error}")

    all_results.append(test_results)


# Generate a simple comparison summary
comparison_summary = []

for result in all_results:
    summary = {
        "test_name": result["test_name"],
        "prompts": {}
    }

    for prompt_type in ["initial", "improved"]:
        output = result[prompt_type]

        if isinstance(output, dict) and "error" not in output:
            summary["prompts"][prompt_type] = {
                "functional_requirements": len(
                    output["functional_requirements"]
                ),
                "non_functional_requirements": len(
                    output["non_functional_requirements"]
                ),
                "stakeholders": len(output["stakeholders"]),
                "missing_fields": len(output["missing_fields"]),
                "open_questions": len(output["open_questions"])
            }
        else:
            summary["prompts"][prompt_type] = {
                "status": "Failed",
                "error": output.get("error", "Unknown error")
            }

    comparison_summary.append(summary)


# Save complete results and summary
output_data = {
    "test_results": all_results,
    "comparison_summary": comparison_summary
}

output_path = Path("prompt_comparison_results.json")

output_path.write_text(
    json.dumps(
        output_data,
        indent=4,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print("\n" + "=" * 60)
print("PROMPT COMPARISON SUMMARY")
print("=" * 60)

print(json.dumps(
    comparison_summary,
    indent=4,
    ensure_ascii=False
))

print("\nResults saved to:")
print(output_path.resolve())
