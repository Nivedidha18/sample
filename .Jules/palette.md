# Palette's Journal - Critical UX/Accessibility Learnings

## 2026-06-27 - Semantic Labels and Layout Consistency
**Learning:** In this project's CSS architecture, simulation parameter labels were originally implemented as `div` elements (block-level). Converting them to semantic `<label>` elements (inline-level by default) causes layout shifts or alignment issues unless explicitly set to `display: block`. Additionally, for complex SPAs with custom view transitions, standard form label association (`for` attribute) is critical for assistive technologies to correctly identify the context of inputs when they are revealed dynamically.

**Action:** When converting non-semantic labels to `<label>`, always verify the default display property and ensure `for` attributes match the corresponding input `id`.
