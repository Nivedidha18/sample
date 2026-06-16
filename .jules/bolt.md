## 2024-06-16 - [High-frequency physics loop optimization]
**Learning:** High-frequency physics loops in JavaScript can be significantly optimized by pre-computing constants, using direct multiplication instead of `Math.pow(x, 3)`, and utilizing `Math.cbrt(x)` for cube roots. Additionally, reducing fixed-point iterations in the ODE solver when convergence is reached early provides a major speedup without loss of accuracy.
**Action:** Always look for redundant calculations and expensive Math functions inside tight loops (O(N) where N > 10,000). Pre-compute reciprocals and composite constants.
