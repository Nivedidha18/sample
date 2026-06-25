## 2025-05-15 - Physics Loop Optimization
**Learning:** Significant performance gains (~4.7x speedup) were achieved by hoisting constants, replacing `Math.pow` with direct multiplications, and using `Math.cbrt` for cube roots in the high-frequency physics simulation loop. Reducing internal ODE solver iterations from 20 to 7 maintained numerical accuracy (tolerance < 1e-13) while further reducing overhead.
**Action:** Always check high-frequency loops for redundant calculations and prefer native Math functions like `Math.cbrt` or direct multiplication over `Math.pow`.
