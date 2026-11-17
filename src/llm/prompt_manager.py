
from pathlib import Path


# Get the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Prompts directory
PROMPTS_DIR = PROJECT_ROOT / "prompts"


def load_prompt(prompt_type: str) -> str:
    """
    Load a prompt from the prompts directory.

    prompt_type must be either 'initial' or 'improved'.
    """

    prompt_files = {
        "initial": "initial_prompt.txt",
        "improved": "improved_prompt.txt"
    }

    if prompt_type not in prompt_files:
        raise ValueError(
            "Invalid prompt type. Use 'initial' or 'improved'."
        )

    prompt_path = PROMPTS_DIR / prompt_files[prompt_type]

    if not prompt_path.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {prompt_path}"
        )

    return prompt_path.read_text(encoding="utf-8")
