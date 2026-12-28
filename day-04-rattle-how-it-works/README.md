# Day 4 — How Rattle Works (`requires` / `ensures`)

In Day 4 (Rattle Part 2), we broke down how Rattle eliminates runtime array out-of-bounds crashes at **compile time**.

## Two Rules for Every Function
- **`requires`**: Precondition (rule the caller must satisfy for the input)
- **`ensures`**: Postcondition (mathematical guarantee for the output)

## Concrete CS Example: `Vec::at`
See [`vec_at_example.rtl`](./vec_at_example.rtl) for an illustrative example showing how `requires index < self.len()` lets the **AnTT** proof checker prove out-of-bounds access is impossible at compile time — meaning **0 runtime bounds check**, verified to x86 machine bytes.

## AI Agent Skills Twist
Anthropic also includes **Agent Skills** in the repository so AI models can write both Rattle code and its mathematical proofs, while the compiler checks correctness automatically.
