# Bolt's Performance Journal

## 2026-06-21 - Physics Simulation Loop Optimization
**Learning:** High-frequency loops in physics simulations (50,000+ iterations) are sensitive to redundant calculations and property lookups. Replacing `Math.pow(x, 1/3)` with `Math.cbrt(x)` and hoisting constants (like `4/3 * Math.PI`) provides a significant speedup. Reducing equilibrium iterations from 20 to 7 maintained sufficient precision while saving cycles.
**Action:** Always hoist constants and use dedicated Math functions like `Math.cbrt` or `Math.sqrt` instead of `Math.pow` for common powers in performance-critical loops.
