## 2025-06-12 - Improved Accessibility of Form Elements and Navigation
**Learning:** Many interactive elements were using `div` for labels, which prevents screen readers from correctly associating descriptive text with form inputs. Additionally, missing `aria-current` on navigation made it difficult for users to know which page they were on.
**Action:** Use semantic `<label>` elements with `for` attributes and `aria-current="page"` for active navigation links. Use `aria-hidden="true"` for decorative icons to reduce noise for screen reader users.
