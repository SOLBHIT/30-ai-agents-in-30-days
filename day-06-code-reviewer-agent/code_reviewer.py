"""
Day 6/30 — Free AI Code & Assignment Proofreader Agent
Series: 30 AI Agents in 30 Days (Rs. 0 budget, normal laptop)

Usage:
    python day-06-code-reviewer-agent/code_reviewer.py path/to/solution.cpp
    python day-06-code-reviewer-agent/code_reviewer.py path/to/script.py
    python day-06-code-reviewer-agent/code_reviewer.py path/to/assignment.txt --mode grammar
"""

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Load GEMINI_API_KEY safely from .env (never hardcode API keys!)
load_dotenv()

MODEL_NAME = os.getenv("GEMINI_MODEL") or "gemini-2.5-flash"
OUTPUT_FILE = Path("review.md")

# Simple ANSI terminal colors for readable output
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
RESET = "\033[0m"


def read_source_file(file_path: Path) -> str:
    """Step 1: Read the target .cpp, .py, or assignment text file."""
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def add_line_numbers(code: str) -> str:
    """Prefix every line with its 1-based line number so Gemini cites exact lines accurately."""
    lines = code.splitlines()
    width = max(1, len(str(len(lines))))
    return "\n".join(f"{idx:>{width}}: {line}" for idx, line in enumerate(lines, start=1))


def build_code_review_prompt(code: str, filename: str) -> str:
    """Step 2: Strict Senior Software Engineer 4-point review prompt."""
    numbered_code = add_line_numbers(code)
    return (
        "Act as a strict Senior Software Engineer reviewing a student's DSA / lab code. "
        f"Analyze `{filename}` below (line numbers are prefixed as `N: `) and return clean Markdown "
        "with EXACTLY these 4 sections:\n\n"
        "1. ## Hidden / Logical Bugs (cite exact line numbers if any)\n"
        "2. ## Failing Edge Cases (e.g., empty input, integer overflow, negative values, bounds)\n"
        "3. ## Current Time & Space Complexity (Big-O notation)\n"
        "4. ## Clean Optimized Fix (full corrected code WITHOUT line number prefixes, e.g., O(n^2) -> O(n) if possible)\n\n"
        "Keep every point concise, practical, and easy for a CS/IT student to apply immediately.\n\n"
        f"Code (`{filename}`):\n```\n{numbered_code}\n```"
    )


def build_grammar_prompt(text: str, filename: str) -> str:
    """Optional mode: Proofread college assignments, essays, or reports."""
    return (
        "Act as a strict academic editor proofreading a college assignment. "
        f"Review `{filename}` below and return clean Markdown with EXACTLY these 3 sections:\n\n"
        "1. ## Grammar, Spelling & Clarity Issues (original -> corrected)\n"
        "2. ## Structural / Tone Improvements\n"
        "3. ## Clean Polished Version\n\n"
        f"Text:\n{text}"
    )


def print_colored_report(report: str) -> None:
    """Step 3a: Print a lightweight color-coded summary in the terminal."""
    print(f"\n{CYAN}{'=' * 56}{RESET}")
    for line in report.splitlines():
        if line.startswith("## "):
            print(f"{YELLOW}{line}{RESET}")
        elif any(tag in line.lower() for tag in ("bug", "error", "overflow", "tle", "out-of-bounds")):
            print(f"{RED}{line}{RESET}")
        elif any(tag in line.lower() for tag in ("o(n)", "fix", "optimized", "corrected")):
            print(f"{GREEN}{line}{RESET}")
        else:
            print(line)
    print(f"{CYAN}{'=' * 56}{RESET}\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AI Code Reviewer & Assignment Proofreader Agent (Day 6/30)"
    )
    parser.add_argument("file", type=Path, help="Path to .cpp, .py, or .txt/.md file")
    parser.add_argument(
        "--mode",
        choices=["code", "grammar"],
        default="code",
        help="Choose 'code' (default) or 'grammar' proofreading mode",
    )
    args = parser.parse_args()

    target = args.file
    if not target.exists() or not target.is_file():
        print(f"{RED}Error: File not found -> {target}{RESET}")
        sys.exit(1)

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print(f"{RED}Error: GEMINI_API_KEY not found. Add it to your .env file first.{RESET}")
        sys.exit(1)

    print(f"{CYAN}Reading file: {target} ...{RESET}")
    try:
        content = read_source_file(target)
    except Exception as exc:
        print(f"{RED}Error: Failed to read file ({exc}).{RESET}")
        sys.exit(1)

    if not content.strip():
        print(f"{YELLOW}Warning: File is empty.{RESET}")
        sys.exit(1)

    prompt = (
        build_code_review_prompt(content, target.name)
        if args.mode == "code"
        else build_grammar_prompt(content, target.name)
    )

    print(f"{CYAN}Running {args.mode} review with {MODEL_NAME} ...{RESET}")
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
    except Exception as exc:
        print(
            f"{RED}Error: Gemini API request failed ({exc}). "
            f"Check your API key, quota (429), or internet connection.{RESET}"
        )
        sys.exit(1)

    report = response.text or ""
    print_colored_report(report)

    # Step 3b: Save full Markdown report to review.md
    OUTPUT_FILE.write_text(report, encoding="utf-8")
    print(f"{GREEN}Done! Full review saved to: {OUTPUT_FILE.resolve()}{RESET}")


if __name__ == "__main__":
    main()
