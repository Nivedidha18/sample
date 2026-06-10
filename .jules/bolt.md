## 2026-06-10 - [Physics Simulation Optimization]
**Learning:** High-frequency loops (like numerical integrators) in JavaScript suffer from redundant expensive operations like `Math.pow`. Precomputing loop-invariant constants and reciprocals significantly reduces execution time. `Math.cbrt(x)` is also faster than `Math.pow(x, 1/3)`.
**Action:** Always hoist invariant calculations out of numerical loops. Replace `Math.pow` with direct multiplication for squares/cubes and use specific root functions (`Math.sqrt`, `Math.cbrt`) where available.
