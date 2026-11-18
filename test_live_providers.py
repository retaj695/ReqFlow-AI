import os

from dotenv import load_dotenv
from openai import OpenAI
from src.llm.llm_provider import PROVIDERS

load_dotenv()


def test_live_providers():

    print("=" * 60)
    print("LIVE LLM PROVIDERS TEST")
    print("=" * 60)

    results = []

    for provider in PROVIDERS:

        name = provider["name"]
        api_key = os.getenv(provider["key"])

        print(f"\nTesting {name.upper()}...")

        if not api_key:
            print(f"SKIPPED: {name} API key is not configured.")
            results.append((name, "SKIPPED"))
            continue

        try:
            client = OpenAI(
                base_url=provider["base_url"],
                api_key=api_key,
                timeout=30,
                max_retries=0
            )

            response = client.chat.completions.create(
                model=provider["model"],
                messages=[
                    {
                        "role": "user",
                        "content": "Reply with exactly: CONNECTION_OK"
                    }
                ],
                temperature=0
            )

            content = response.choices[0].message.content

            if content and content.strip() == "CONNECTION_OK":
                print(f"PASS: {name} connection successful.")
                print(f"Response: {content.strip()}")
                results.append((name, "PASS"))
            else:
                print(f"FAIL: {name} returned an unexpected response.")
                print(f"Response: {content}")
                results.append((name, "FAIL"))

        except Exception as error:
            print(f"FAIL: {name} connection failed.")
            print(f"Error: {error}")
            results.append((name, "FAIL"))

    print("\n" + "=" * 60)
    print("LIVE PROVIDERS SUMMARY")
    print("=" * 60)

    for name, status in results:
        print(f"{name}: {status}")

    passed = sum(status == "PASS" for _, status in results)
    failed = sum(status == "FAIL" for _, status in results)
    skipped = sum(status == "SKIPPED" for _, status in results)

    print("\nPassed:", passed)
    print("Failed:", failed)
    print("Skipped:", skipped)

    print("\n" + "=" * 60)


if __name__ == "__main__":
    test_live_providers()