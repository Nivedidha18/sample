## 2026-02-14 - Semantic Label Conversion
**Learning:** Converting `div` elements to semantic `<label>` elements can break layouts because labels are `display: inline` by default.
**Action:** Always verify the CSS and apply `display: block` or similar if the original element was block-level to maintain visual consistency.
