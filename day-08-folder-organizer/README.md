# Day 8 — Auto Downloads & Folder Organizer Agent (Week 2 Kickoff!)

Messy `Downloads` folder full of random PDFs, screenshots, ZIPs, and code files? This Python agent sorts everything into clean category folders in **under a second** — with **zero deletions**, **zero overwrites**, and a safe **`--dry-run`** preview mode.

## Run It

1. Make sure requirements are installed at the repo root (see root [`README.md`](../README.md)).
2. **Preview first (recommended!):**
   ```bash
   python day-08-folder-organizer/folder_organizer.py --dry-run
   ```
3. **Organize your `Downloads` folder:**
   ```bash
   python day-08-folder-organizer/folder_organizer.py
   ```
4. **Target a custom folder + AI sorting for unknown file types:**
   ```bash
   python day-08-folder-organizer/folder_organizer.py "C:/path/to/messy/folder" --ai --dry-run
   ```

## Safety Features
- **No deletions:** Files are only moved into subfolders.
- **No overwrites:** Colliding filenames are renamed safely (`file (1).pdf`, `file (2).pdf`).
- **Skips active downloads & hidden files:** Ignores `.crdownload`, `.part`, `.tmp`, and dotfiles.
- **Offline fallback:** Fast extension sorting works without internet; `--ai` uses the free Gemini API only for unknown extensions and falls back to `Other` cleanly on any error.
