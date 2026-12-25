# Day 1 — AI PDF-to-Notes & Exam Questions Agent

Don't have time to read a 40–50 page college PDF before an exam? This lightweight Python agent extracts the text and turns it into crisp revision notes, key formulas, and 5 probable exam questions with short answers in seconds.

## Run It

1. Make sure you installed requirements and created `.env` from the repo root (see root [`README.md`](../README.md)).
2. Run:
   ```bash
   python day-01-pdf-notes-agent/pdf_notes_agent.py path/to/your_notes.pdf
   ```
3. Open `notes.md` to view your ready revision sheet!

## Common Bug & Fix

- **Problem:** `Warning: No selectable text found in this PDF.`
- **Cause:** Your PDF is made of scanned mobile photos (image-based PDF), so `pypdf` cannot extract text directly.
- **Fix:** Run OCR on the PDF first or use Gemini's native file-upload feature for image-based PDFs.
