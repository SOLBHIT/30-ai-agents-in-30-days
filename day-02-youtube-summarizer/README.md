# Day 2 — YouTube Lecture Summarizer Agent

Turn a 2-hour coding or college lecture into clean Markdown revision notes with key `HH:MM:SS` timestamps in seconds — **without downloading the video**.

## Run It

1. Install updated requirements from the repo root:
   ```bash
   pip install -r requirements.txt
   ```
2. Run (supports standard `watch?v=`, `youtu.be/`, `/shorts/`, `/live/`, and `/embed/` URLs):
   ```bash
   python day-02-youtube-summarizer/yt_summarizer.py "https://www.youtube.com/watch?v=VIDEO_ID"
   ```
3. Open `lecture_summary.md` to view your notes and timestamps!

## Common Bug & Fix

- **Problem:** Script crashes on `youtube-transcript-api` v1.x or throws errors on Hindi lectures.
- **Fix:** `yt_summarizer.py` uses the v1.x `YouTubeTranscriptApi().fetch(video_id, languages=["en", "hi"])` API with `.start` / `.text` snippet attributes, clean `try/except` error handling, and `HH:MM:SS` timestamp formatting.
