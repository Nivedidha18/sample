## 2026-06-30 - Standardizing Label-Input Associations
**Learning:** In a dense UI with many numerical inputs (like a simulation engine), semantic labels with `for` attributes significantly improve accessibility and click targets. When converting from `div`-based labels to semantic `<label>`, adding `display: block` is crucial to maintain layout consistency since labels are inline by default.
**Action:** Always prefer `<label for="id">` over generic `div` or `span` for input labels. Check the default display property when refactoring elements.
