# Day 2 — YouTube Lecture Summarizer Agent

Turn a 2-hour coding or college lecture into clean Markdown revision notes with key timestamps in seconds — **without downloading the video**.

## Run It

1. Install updated requirements from the repo root:
   ```bash
   pip install -r requirements.txt
   ```
2. Run:
   ```bash
   python day-02-youtube-summarizer/yt_summarizer.py "https://www.youtube.com/watch?v=VIDEO_ID"
   ```
3. Open `lecture_summary.md` to view your notes and timestamps!

## Common Bug & Fix

- **Problem:** Script throws a transcript error on Hindi lectures.
- **Fix:** `yt_summarizer.py` passes `languages=["en", "hi"]` to `YouTubeTranscriptApi.get_transcript(...)` automatically.
