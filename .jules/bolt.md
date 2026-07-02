# Bolt Performance Journal

## 2025-05-15 - Optimize Physics Simulation Loop
**Learning:** High-frequency loops in physics simulations are sensitive to expensive operations like `Math.pow`. Replacing these with direct multiplication and using `Math.cbrt` for cube roots significantly reduces execution time. Additionally, reducing iterations in iterative solvers (like the equilibrium radius calculation) from 20 to 7 maintains sufficient numerical accuracy (tolerance < 1e-12) for this application while providing a massive speed boost.
**Action:** Always audit high-frequency loops for `Math.pow` calls and loop-invariant calculations that can be hoisted. Verify iterative solvers for optimal iteration counts.
