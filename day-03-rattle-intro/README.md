# Day 3 — Anthropic's Rattle: Why Verified Code Matters

In Day 3 of our 30-Day AI & Coding Series, we paused to decode **Rattle** — Anthropic's open-source programming language launched on December 17, 2026.

- **Official Repo:** [github.com/anthropics/rattle](https://github.com/anthropics/rattle)

## The Problem
AI can write code in 10 seconds, but developers spend hours dealing with **"almost right"** code — hidden bugs and security flaws that look fine until they hit production.

## Rattle's Core Idea
Instead of relying only on human code review, write **mathematical proofs alongside your code**.

```text
1. Rattle Source (Rust-like systems language)
        ↓
2. AnTT Proof Checker (built-in mathematical proof assistant)
        ↓
3. Verified x86 Machine Bytes (down to the processor model)
```

## Already Highlighted in the Repo
- Verified Compiler
- Verified Ray Tracer

Next up: [**Day 4 — How Rattle Works (`requires` / `ensures`)**](../day-04-rattle-how-it-works).
