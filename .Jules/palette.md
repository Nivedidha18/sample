## 2025-05-22 - Improving Form Accessibility in Simulation Platform

**Learning:** When converting `div`-based labels to semantic `<label>` elements in a dark-themed, highly-styled UI, ensuring `display: block` is explicitly set on the label class is critical to prevent layout shifts, as labels are inline by default. Additionally, associating labels with inputs via `for` and `id` attributes is a fundamental accessibility win that improves touch targets and screen reader support without changing the visual design.

**Action:** Always verify that input `id`s exist and match label `for` attributes. Ensure decorative elements like emojis are marked with `aria-hidden="true"` to reduce screen reader noise in data-heavy interfaces.
