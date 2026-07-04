## 2025-05-15 - Accessibility & Mobile UX Audit

**Learning:** The application uses modern CSS but lacks basic semantic HTML and ARIA attributes in key interactive areas. Specifically, input labels were implemented as divs without association, icon-only buttons lacked accessible names, and dynamic content updates were not announced to screen readers. Additionally, mobile UX could be improved by providing hints for virtual keyboards on numeric inputs.

**Action:** Standardize on semantic <label> elements with 'for' attributes, add 'aria-label' to icon-only buttons, 'aria-live' for dynamic results, and 'inputmode' for numeric inputs across all simulation and form pages.
