"""
Day 8/30 — Auto Downloads & Folder Organizer Agent
Series: 30 AI Agents in 30 Days (Rs. 0 budget, normal laptop)

Usage:
    python day-08-folder-organizer/folder_organizer.py --dry-run
    python day-08-folder-organizer/folder_organizer.py
    python day-08-folder-organizer/folder_organizer.py "C:/path/to/messy/folder" --ai --dry-run
"""

import argparse
import os
import re
import shutil
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

MODEL_NAME = os.getenv("GEMINI_MODEL") or "gemini-2.5-flash"

# Step 1: Fast extension-based buckets (works offline in milliseconds)
EXTENSION_MAP: dict[str, str] = {
    # PDFs & Documents
    ".pdf": "PDFs",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".md": "Documents",
    ".rtf": "Documents",
    ".odt": "Documents",
    ".ppt": "Documents",
    ".pptx": "Documents",
    ".xls": "Documents",
    ".xlsx": "Documents",
    ".csv": "Documents",
    # Images
    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",
    ".webp": "Images",
    ".svg": "Images",
    ".bmp": "Images",
    ".heic": "Images",
    ".ico": "Images",
    # Videos & Audio
    ".mp4": "Videos",
    ".mkv": "Videos",
    ".mov": "Videos",
    ".avi": "Videos",
    ".webm": "Videos",
    ".mp3": "Audio",
    ".wav": "Audio",
    ".m4a": "Audio",
    ".flac": "Audio",
    ".ogg": "Audio",
    # Code & Data
    ".py": "Code",
    ".cpp": "Code",
    ".c": "Code",
    ".h": "Code",
    ".java": "Code",
    ".js": "Code",
    ".mjs": "Code",
    ".ts": "Code",
    ".html": "Code",
    ".css": "Code",
    ".json": "Code",
    ".yaml": "Code",
    ".yml": "Code",
    ".sql": "Code",
    ".ipynb": "Code",
    # Archives & Installers
    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
    ".exe": "Installers",
    ".msi": "Installers",
    ".dmg": "Installers",
    ".deb": "Installers",
    ".apk": "Installers",
}

ALLOWED_AI_CATEGORIES = [
    "PDFs",
    "Documents",
    "Images",
    "Videos",
    "Audio",
    "Code",
    "Archives",
    "Installers",
    "Study",
    "Other",
]

# Skip incomplete downloads and temporary OS files
SKIP_EXTENSIONS = {".crdownload", ".part", ".tmp", ".download"}


def safe_destination_path(dest_dir: Path, filename: str) -> Path:
    """Never overwrite an existing file: append (1), (2), etc. on name collision."""
    candidate = dest_dir / filename
    if not candidate.exists():
        return candidate

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 1
    while True:
        candidate = dest_dir / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def classify_with_gemini(client: object, filename: str) -> str:
    """Step 2: Ask Gemini to classify unknown/ambiguous filenames into one safe bucket."""
    prompt = (
        f"Classify this file into EXACTLY ONE category from this list: "
        f"{', '.join(ALLOWED_AI_CATEGORIES)}.\n"
        f"Filename: {filename}\n"
        "Reply with ONLY the single category name and nothing else."
    )
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        raw = (response.text or "").strip()
        cleaned = re.sub(r"[^A-Za-z]", "", raw)
        for cat in ALLOWED_AI_CATEGORIES:
            if cleaned.lower() == cat.lower():
                return cat
    except Exception as exc:
        print(f"  [AI fallback -> Other] Could not classify '{filename}': {exc}")
    return "Other"


def get_gemini_client() -> object | None:
    """Initialize Gemini client only if --ai is requested and GEMINI_API_KEY exists."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Warning: GEMINI_API_KEY not found in .env. Falling back to 'Other' for unknown files.")
        return None
    try:
        from google import genai

        return genai.Client(api_key=api_key)
    except Exception as exc:
        print(f"Warning: Could not initialize Gemini client ({exc}). Using offline rules only.")
        return None


def organize_folder(target_dir: Path, dry_run: bool = False, use_ai: bool = False) -> None:
    """Scan target_dir and sort top-level files safely into category subfolders."""
    if not target_dir.exists() or not target_dir.is_dir():
        print(f"Error: Valid folder path required. Got: {target_dir}")
        sys.exit(1)

    start = time.perf_counter()
    client = get_gemini_client() if use_ai else None

    files = [
        p
        for p in sorted(target_dir.iterdir())
        if p.is_file()
        and not p.name.startswith(".")
        and p.suffix.lower() not in SKIP_EXTENSIONS
    ]

    if not files:
        print(f"Nothing to organize in: {target_dir}")
        return

    mode_label = "DRY RUN (preview only)" if dry_run else "LIVE MOVE"
    print(f"\nScanning {len(files)} file(s) in: {target_dir} [{mode_label}]\n")

    counts: dict[str, int] = {}
    for file_path in files:
        ext = file_path.suffix.lower()
        category = EXTENSION_MAP.get(ext)

        if not category:
            category = classify_with_gemini(client, file_path.name) if client else "Other"

        dest_dir = target_dir / category
        dest_path = safe_destination_path(dest_dir, file_path.name)
        counts[category] = counts.get(category, 0) + 1

        if dry_run:
            print(f"  [PREVIEW] {file_path.name}  ->  {category}/{dest_path.name}")
        else:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(file_path), str(dest_path))
            print(f"  [MOVED]   {file_path.name}  ->  {category}/{dest_path.name}")

    elapsed = time.perf_counter() - start
    print("\nSummary:")
    for cat, cnt in sorted(counts.items()):
        print(f"  - {cat}: {cnt} file(s)")
    print(f"\nDone in {elapsed:.2f}s! ({'No files were moved.' if dry_run else 'Zero files deleted or overwritten.'})")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Auto Downloads & Folder Organizer Agent (Day 8/30)"
    )
    parser.add_argument(
        "folder",
        nargs="?",
        type=Path,
        default=Path.home() / "Downloads",
        help="Folder to organize (default: ~/Downloads)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without moving any files",
    )
    parser.add_argument(
        "--ai",
        action="store_true",
        help="Use free Gemini API to categorize unknown file extensions",
    )
    args = parser.parse_args()
    organize_folder(args.folder.expanduser(), dry_run=args.dry_run, use_ai=args.ai)


if __name__ == "__main__":
    main()
