## 2025-06-20 - Restoring and Enhancing Navigation Accessibility

**Learning:** Standalone templates like `sim.html` that don't extend `base.html` can easily drift and lose critical UI components like navbars. Restoring these components provides an opportunity to implement full ARIA patterns (like the Tab pattern) which significantly improves the experience for screen reader users compared to simple link-based navigation.

**Action:** When restoring or adding navigation, always use semantic roles (`tablist`, `tab`) and manage accessibility states (`aria-selected`) in sync with visual states. Distinguish multiple navigation areas (top vs. bottom) using unique `aria-label`s.
