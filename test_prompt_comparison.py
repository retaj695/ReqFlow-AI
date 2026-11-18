
import json
from pathlib import Path

from src.llm.information_extractor import InformationExtractor


test_cases = [
{
    "name": "Test 1 - Normal Input",
    "message": """
    The project name is Library Management System.
    I want to build a system where users can log in.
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

            requirement_data, correction = (
                extractor.extract_requirements(
                    user_message=test["message"]
                )
            )

            test_results[prompt_type] = {
                "status": "completed",
                "requirement_data": requirement_data,
                "correction": correction
            }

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

            status = (
                "api_unavailable"
                if is_api_unavailable(error)
                else "failed"
            )

            test_results[prompt_type] = {
                "status": status,
                "error": str(error)
            }

            print(f"\n{status.upper()}: {error}")

    all_results.append(test_results)


# Generate comparison summary

comparison_summary = []

for result in all_results:

    summary = {
        "test_name": result["test_name"],
        "prompts": {}
    }

    for prompt_type in ["initial", "improved"]:

        output = result[prompt_type]

        if output["status"] == "completed":

            requirement_data = output["requirement_data"]
            correction = output["correction"]

            summary["prompts"][prompt_type] = {
                "status": "completed",

                "functional_requirements": len(
                    requirement_data["functional_requirements"]
                ),

                "non_functional_requirements": len(
                    requirement_data["non_functional_requirements"]
                ),

                "technical_constraints": len(
                    requirement_data["technical_constraints"]
                ),

                "stakeholders": len(
                    requirement_data["stakeholders"]
                ),

                "missing_fields": len(
                    requirement_data["missing_fields"]
                ),

                "open_questions": len(
                    requirement_data["open_questions"]
                ),

                "correction_action": correction["action"],

                "needs_clarification": correction[
                    "needs_clarification"
                ]
            }

        else:

            summary["prompts"][prompt_type] = {
                "status": output["status"],
                "error": output["error"]
            }

    comparison_summary.append(summary)


# Calculate execution statistics

all_statuses = [
    result[prompt_type]["status"]
    for result in all_results
    for prompt_type in ["initial", "improved"]
]

completed = all_statuses.count("completed")
failed = all_statuses.count("failed")
api_unavailable = all_statuses.count("api_unavailable")


# Save complete results and summary

output_data = {
    "test_results": all_results,
    "comparison_summary": comparison_summary,
    "execution_summary": {
        "total_runs": len(all_statuses),
        "completed": completed,
        "failed": failed,
        "api_unavailable": api_unavailable
    }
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


# Print comparison summary

print("\n" + "=" * 60)
print("PROMPT COMPARISON SUMMARY")
print("=" * 60)

print(json.dumps(
    comparison_summary,
    indent=4,
    ensure_ascii=False
))


# Print execution summary

print("\n" + "=" * 60)
print("EXECUTION SUMMARY")
print("=" * 60)

for result in all_results:

    for prompt_type in ["initial", "improved"]:

        status = result[prompt_type]["status"]

        print(
            f'{result["test_name"]} - '
            f'{prompt_type.upper()}: {status}'
        )

print("\nTotal Runs:", len(all_statuses))
print("Completed:", completed)
print("Failed:", failed)
print("API Unavailable:", api_unavailable)

print("\nResults saved to:")
print(output_path.resolve())
