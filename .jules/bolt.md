## 2026-06-13 - [High-frequency physics loop optimization]
**Learning:** Computations involving Math.pow(x, 1/3) in tight loops (50,000 iterations) are significant bottlenecks. Replacing them with Math.cbrt(x) and hoisting constants achieved a ~60% speedup.
**Action:** Always check for redundant Math.pow calls and hoist constant expressions out of loops.
