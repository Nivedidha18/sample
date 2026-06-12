## 2025-05-20 - [Physics Loop Optimization]
**Learning:** High-frequency loops (50k iterations) using Rayleigh-Plesset ODE solvers are significantly slowed down by expensive Math.pow calls and redundant divisions. Replacing Math.pow(x, 1/3) with Math.cbrt(x) and hoisting constants/precomputing reciprocals reduced execution time by ~64%.
**Action:** Always identify high-frequency physics loops and apply hoisting and built-in optimized Math functions (like Math.cbrt) before resorting to more complex algorithmic changes.
