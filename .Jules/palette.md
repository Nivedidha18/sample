## 2025-05-22 - [Standardizing Accessibility Patterns]
**Learning:** Consistently using semantic `<label>` elements with `for` attributes and `aria-current="page"` for active navigation significantly improves the experience for screen reader users and keyboard navigation. This project currently uses many `div` elements for labels which should be converted.
**Action:** Always prefer semantic `<label>` tags over styled `div` or `span` for form fields. Ensure all interactive navigation elements dynamically update `aria-current`.
