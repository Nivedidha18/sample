## 2025-05-15 - Form accessibility pattern for simulation platforms
**Learning:** Simulation platforms often use complex layouts with custom components that might neglect basic HTML semantics. Converting non-semantic `div` labels to `<label>` elements with `for` attributes is a high-impact, low-effort way to improve accessibility for screen readers and touch users.
**Action:** Always check if labels are semantically associated with their inputs in form-heavy views like simulation parameter panels.

## 2025-05-15 - CSS considerations for semantic HTML conversion
**Learning:** When converting block-level elements (like `div`) to semantic elements (like `label`), the default browser styling (inline for labels) can break existing layouts.
**Action:** Explicitly set `display: block` or the appropriate layout property on the new semantic element to match the previous design's intent.
