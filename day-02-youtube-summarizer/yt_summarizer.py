"""
Day 2/30 — YouTube Lecture Summarizer Agent
Series: 30 AI Agents in 30 Days (Rs. 0 budget, normal laptop)

Usage:
    python yt_summarizer.py "https://www.youtube.com/watch?v=VIDEO_ID"
"""

import os
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from dotenv import load_dotenv
from google import genai
from youtube_transcript_api import YouTubeTranscriptApi

# Load GEMINI_API_KEY safely from .env (never hardcode API keys!)
load_dotenv()

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
OUTPUT_FILE = Path("lecture_summary.md")


def extract_video_id(url: str) -> str:
    """Step 1: Extract the 11-character YouTube video ID from a URL."""
    parsed = urlparse(url.strip())
    if parsed.hostname in ("youtu.be",):
        return parsed.path.lstrip("/")[:11]
    query_id = parse_qs(parsed.query).get("v", [None])[0]
    if query_id:
        return query_id[:11]
    if len(url.strip()) == 11:
        return url.strip()
    raise ValueError(f"Could not extract YouTube video ID from: {url}")


def fetch_transcript(video_id: str) -> str:
    """Step 2: Pull timestamped transcript without downloading the video."""
    # Fix: pass both English & Hindi so Hindi lectures don't throw errors
    entries = YouTubeTranscriptApi.get_transcript(video_id, languages=["en", "hi"])
    lines = []
    for item in entries:
        sec = int(item.get("start", 0))
        mm, ss = divmod(sec, 60)
        lines.append(f"[{mm:02d}:{ss:02d}] {item.get('text', '').strip()}")
    return "\n".join(lines)


def build_summary_prompt(transcript: str) -> str:
    """Step 3: Crisp revision prompt with exact timestamps."""
    return (
        "Act as a computer science study assistant. "
        "Summarize this YouTube lecture transcript into clean Markdown with:\n\n"
        "1. ## Key Concepts (crisp bullet points)\n"
        "2. ## Important Formulas / Definitions\n"
        "3. ## Key Timestamps (with short description of each section)\n\n"
        "Transcript:\n"
        f"{transcript}"
    )


def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python yt_summarizer.py "<youtube_url>"')
        sys.exit(1)

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found. Add it to your .env file first.")
        sys.exit(1)

    video_id = extract_video_id(sys.argv[1])
    print(f"Fetching transcript for video ID: {video_id} ...")
    transcript = fetch_transcript(video_id)

    print(f"Summarizing with {MODEL_NAME} ...")
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=build_summary_prompt(transcript),
    )

    OUTPUT_FILE.write_text(response.text or "", encoding="utf-8")
    print(f"Done! Lecture summary saved to: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()
