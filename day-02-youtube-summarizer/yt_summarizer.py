"""
Day 2/30 — YouTube Lecture Summarizer Agent
Series: 30 AI Agents in 30 Days (Rs. 0 budget, normal laptop)

Usage:
    python day-02-youtube-summarizer/yt_summarizer.py "https://www.youtube.com/watch?v=VIDEO_ID"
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

MODEL_NAME = os.getenv("GEMINI_MODEL") or "gemini-2.5-flash"
OUTPUT_FILE = Path("lecture_summary.md")


def extract_video_id(url: str) -> str:
    """Step 1: Extract the 11-character YouTube video ID from standard, short, live, or embed URLs."""
    cleaned = url.strip()
    if len(cleaned) == 11 and "/" not in cleaned and "?" not in cleaned:
        return cleaned

    parsed = urlparse(cleaned)
    host = (parsed.hostname or "").lower()
    path_parts = [p for p in parsed.path.split("/") if p]

    if host in ("youtu.be", "www.youtu.be") and path_parts:
        return path_parts[0][:11]

    query_id = parse_qs(parsed.query).get("v", [None])[0]
    if query_id:
        return query_id[:11]

    # Handle /shorts/<id>, /live/<id>, /embed/<id>
    for prefix in ("shorts", "live", "embed"):
        if prefix in path_parts:
            idx = path_parts.index(prefix)
            if idx + 1 < len(path_parts):
                return path_parts[idx + 1][:11]

    raise ValueError(f"Could not extract YouTube video ID from: {url}")


def format_timestamp(seconds: float) -> str:
    """Format seconds as HH:MM:SS so 2-hour lectures read cleanly (e.g., 02:00:05)."""
    total_sec = max(0, int(seconds))
    hours, rem = divmod(total_sec, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def fetch_transcript(video_id: str) -> str:
    """Step 2: Pull timestamped transcript using youtube-transcript-api v1.x without downloading the video."""
    # Fix: v1.x uses instance method .fetch(...) returning snippet objects with .start / .text attributes
    fetched = YouTubeTranscriptApi().fetch(video_id, languages=["en", "hi"])
    lines = []
    for item in fetched:
        ts = format_timestamp(item.start)
        text = (item.text or "").strip()
        if text:
            lines.append(f"[{ts}] {text}")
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
        print('Usage: python day-02-youtube-summarizer/yt_summarizer.py "<youtube_url>"')
        sys.exit(1)

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found. Add it to your .env file first.")
        sys.exit(1)

    try:
        video_id = extract_video_id(sys.argv[1])
    except ValueError as exc:
        print(f"Error: {exc}")
        sys.exit(1)

    print(f"Fetching transcript for video ID: {video_id} ...")
    try:
        transcript = fetch_transcript(video_id)
    except Exception as exc:
        print(
            f"Error: Could not fetch transcript ({exc}). "
            "The video may have captions disabled or no English/Hindi subtitles."
        )
        sys.exit(1)

    if not transcript.strip():
        print("Warning: Transcript is empty.")
        sys.exit(1)

    print(f"Summarizing with {MODEL_NAME} ...")
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=build_summary_prompt(transcript),
        )
    except Exception as exc:
        print(f"Error: Gemini API request failed ({exc}). Check your API key, quota (429), or internet connection.")
        sys.exit(1)

    OUTPUT_FILE.write_text(response.text or "", encoding="utf-8")
    print(f"Done! Lecture summary saved to: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()
