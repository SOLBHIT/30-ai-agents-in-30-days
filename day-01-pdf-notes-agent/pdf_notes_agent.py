"""
Day 1/30 — AI PDF-to-Notes & Exam Questions Agent
Series: 30 AI Agents in 30 Days (Rs. 0 budget, normal laptop)

Usage:
    python day-01-pdf-notes-agent/pdf_notes_agent.py path/to/college_notes.pdf
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader

# Load GEMINI_API_KEY safely from .env (never hardcode API keys!)
load_dotenv()

MODEL_NAME = os.getenv("GEMINI_MODEL") or "gemini-2.5-flash"
OUTPUT_FILE = Path("notes.md")


def extract_pdf_text(pdf_path: Path) -> str:
    """Block 1: Read every page of a text-based PDF using pypdf."""
    reader = PdfReader(str(pdf_path))
    pages_text = []

    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages_text.append(f"--- Page {index} ---\n{text.strip()}")

    return "\n\n".join(pages_text)


def build_exam_prompt(pdf_text: str) -> str:
    """Block 2: Strict engineering exam-tutor prompt."""
    return (
        "Act as an engineering exam tutor. "
        "Based ONLY on the study material below, generate clean Markdown output "
        "with exactly these 3 sections:\n\n"
        "1. ## Core Concepts (crisp bullet points)\n"
        "2. ## Key Formulas & Definitions\n"
        "3. ## 5 Most Probable Exam Questions (with short, clear answers)\n\n"
        "Study Material:\n"
        f"{pdf_text}"
    )


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python day-01-pdf-notes-agent/pdf_notes_agent.py <path/to/file.pdf>")
        sys.exit(1)

    pdf_path = Path(sys.argv[1])
    if not pdf_path.exists() or not pdf_path.is_file() or pdf_path.suffix.lower() != ".pdf":
        print(f"Error: Please provide a valid PDF file. Got: {pdf_path}")
        sys.exit(1)

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found. Add it to your .env file first.")
        sys.exit(1)

    # Block 1: Extract PDF text
    print(f"Reading PDF: {pdf_path} ...")
    try:
        raw_text = extract_pdf_text(pdf_path)
    except Exception as exc:
        print(f"Error: Failed to read PDF ({exc}). Check if the file is corrupted or encrypted.")
        sys.exit(1)

    if not raw_text.strip():
        print(
            "Warning: No selectable text found in this PDF. "
            "If it is a scanned/photo PDF, use OCR or Gemini File Upload instead."
        )
        sys.exit(1)

    # Block 2: Call Gemini API with strict prompt
    print(f"Generating exam notes with {MODEL_NAME} ...")
    try:
        client = genai.Client(api_key=api_key)
        prompt = build_exam_prompt(raw_text)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
    except Exception as exc:
        print(f"Error: Gemini API request failed ({exc}). Check your API key, quota (429), or internet connection.")
        sys.exit(1)

    # Block 3: Save output to notes.md
    output_text = response.text or ""
    OUTPUT_FILE.write_text(output_text, encoding="utf-8")
    print(f"Done! Revision notes saved to: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()
