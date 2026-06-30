# BOLT'S JOURNAL - CRITICAL LEARNINGS ONLY

## 2026-02-12 - Physics Loop Optimization
**Learning:** High-frequency physics loops (50,000+ iterations) are highly sensitive to `Math.pow` calls and redundant constant calculations. Replacing `Math.pow(x, 2)` with `x * x` and `Math.pow(x, 1/3)` with `Math.cbrt(x)`, along with hoisting constants like `(4/3)*Math.PI`, can lead to significant speedups (~7x in this case). Reducing the number of iterations in an internal convergence loop (equilibrium radius) from 20 to 7 also provided major gains without sacrificing numerical stability for this specific model.
**Action:** Always profile high-frequency loops and look for constant hoisting and more efficient mathematical alternatives to `Math.pow`.
