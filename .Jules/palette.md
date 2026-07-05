## 2026-07-05 - Semantic Label Transitions
**Learning:** When converting non-semantic `div` elements used as form labels to semantic `<label>` elements, it is crucial to explicitly set `display: block` in the CSS if the original layout relied on the default block-level behavior of divs. Labels are inline by default and can cause unexpected layout shifts (e.g., labels and inputs appearing on the same line) if not styled correctly.
**Action:** Always verify the computed display property of replaced elements and ensure layout-preserving CSS is applied during semantic upgrades.
