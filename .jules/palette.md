## 2026-07-03 - Preserving Layout when Converting Semantic Labels
**Learning:** Converting `div` elements used as labels to semantic `<label>` elements can break layouts because `label` is an inline element by default, whereas `div` is block-level.
**Action:** Always ensure the CSS class for the new `<label>` includes `display: block;` (or another appropriate display property) to maintain visual consistency with the original design.
