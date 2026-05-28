#!/usr/bin/env python3
import sys
import textwrap
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env", override=True)

from agents.book_scout import BookScout


_BANNER = """
╔══════════════════════════════════════╗
║           B O O K  S C O U T        ║
╚══════════════════════════════════════╝
Tell me what you want to explore — what you're thinking about,
what angles interest you, and why you got curious.

When you're done, press Enter twice.
"""


def get_input_interactive() -> str:
    print(_BANNER)
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line == "" and lines and lines[-1] == "":
            break
        lines.append(line)
    # Strip trailing blank line
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


_PROMPT_FILE = Path(__file__).resolve().parent / "prompt.txt"


def main() -> None:
    if len(sys.argv) > 1:
        user_input = " ".join(sys.argv[1:])
    elif _PROMPT_FILE.exists():
        user_input = _PROMPT_FILE.read_text(encoding="utf-8").strip()
        if not user_input:
            print("prompt.txt is empty. Add something to explore first.", file=sys.stderr)
            sys.exit(1)
        print(f"  ... Reading from prompt.txt", file=sys.stderr)
    else:
        user_input = get_input_interactive()

    if not user_input.strip():
        print("No input provided. Exiting.", file=sys.stderr)
        sys.exit(1)

    scout = BookScout()
    result = scout.run(user_input)
    print("\n" + result)
    _save_log(user_input, result)


def _save_log(user_input: str, result: str) -> None:
    logs_dir = Path(__file__).resolve().parent / "logs"
    logs_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_file = logs_dir / f"{timestamp}.txt"

    wrapped_result = _wrap_text(result.strip())
    wrapped_prompt = _wrap_text(user_input.strip())

    log_file.write_text(
        f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        f"Prompt:\n{'-' * 80}\n{wrapped_prompt}\n{'-' * 80}\n\n"
        f"Recommendation:\n{'-' * 80}\n{wrapped_result}\n",
        encoding="utf-8",
    )
    print(f"\n  ... Saved to logs/{timestamp}.txt", file=sys.stderr)


def _wrap_text(text: str, width: int = 80) -> str:
    lines = []
    for paragraph in text.splitlines():
        if paragraph.strip() == "":
            lines.append("")
        else:
            lines.append(textwrap.fill(paragraph, width=width, break_long_words=False))
    return "\n".join(lines)


if __name__ == "__main__":
    main()
