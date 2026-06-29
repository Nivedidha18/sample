## 2026-06-29 - Form Accessibility in Hybrid Templates
**Learning:** When converting block-level layout elements (like `div`) to semantic form elements (like `label`), the default inline behavior of labels can disrupt the UI layout. In this application, parameter labels required explicit `display: block` to maintain vertical spacing and alignment within the sidebar controls.
**Action:** Always verify the computed display property and visual alignment when upgrading semantic HTML to ensure UX consistency while improving accessibility.
