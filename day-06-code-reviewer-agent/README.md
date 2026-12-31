# Day 6 — Free AI Code & Assignment Proofreader Agent

Tired of hitting **TLE (Time Limit Exceeded)** or **Wrong Answer on Test Case 47** on lab assignments and DSA submissions? This Python agent reads your `.cpp` or `.py` file, catches hidden bugs and edge cases, analyzes Big-O complexity, and writes an optimized fix to `review.md` in seconds.

## Run It

1. Make sure requirements are installed and `.env` is configured at the repo root (see root [`README.md`](../README.md)).
2. Review a C++ or Python solution:
   ```bash
   python day-06-code-reviewer-agent/code_reviewer.py path/to/solution.cpp
   ```
   ```bash
   python day-06-code-reviewer-agent/code_reviewer.py path/to/script.py
   ```
3. *(Bonus)* Proofread a college assignment or report:
   ```bash
   python day-06-code-reviewer-agent/code_reviewer.py path/to/assignment.txt --mode grammar
   ```
4. View the color-coded terminal output and full saved report in `review.md`!

## What It Checks (Strict 4-Point Prompt)
1. **Hidden / Logical Bugs** (exact lines)
2. **Failing Edge Cases** (empty array, integer overflow, negative values, bounds)
3. **Current Time & Space Complexity**
4. **Clean Optimized Fix** (e.g., nested-loop `O(n²)` → HashMap `O(n)`)

Next up: [**Day 7 — Week 1 Mega Recap**](../day-07-week1-recap).
