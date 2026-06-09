## 2025-05-14 - Optimizing Physics Simulation with Math.cbrt and Precomputation

**Learning:** In high-frequency loops (e.g., 50k+ iterations), expensive operations like `Math.pow(x, 1/3)` and repeated divisions by invariant values are major bottlenecks. `Math.cbrt(x)` is significantly faster than `Math.pow(x, 1/3)`, and replacing divisions with multiplications by precomputed reciprocals yields measurable performance gains.

**Action:** For performance-critical calculations, prioritize `Math.cbrt()` over `Math.pow(x, 1/3)`, use direct multiplication for small integer powers, and pull all loop-invariant arithmetic (including reciprocal calculations) outside the loop.
