## 2026-06-25 - Semantic Labeling and ARIA Baseline
**Learning:** The simulation interface relied heavily on non-semantic `div` elements for parameter labels and lacked ARIA attributes for decorative icons and modals. This is a common pattern in the project's standalone templates that breaks form accessibility and causes screen reader noise.
**Action:** Replace `div.param-label` with `<label for="...">` and ensure all decorative emojis or icons use `aria-hidden="true"`. Every icon-only button must have a descriptive `aria-label`.
