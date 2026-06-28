## 2026-02-17 - Optimized Physics Simulation Loop
**Learning:** High-frequency physics loops in JavaScript can be significantly bottlenecked by `Math.pow` calls and redundant state updates. Pre-computing constants (like `4/3 * PI`) and using `Math.cbrt` or direct multiplication (`x*x*x`) provides a massive speedup. Furthermore, reducing internal iterations of ODE solvers (from 20 to 7 in this case) can maintain sufficient accuracy for the application's needs while further reducing execution time.

**Action:** Always hoist constants out of simulation loops. Replace `Math.pow(x, 2)` with `x * x` and `Math.pow(x, 1/3)` with `Math.cbrt(x)`. Benchmark the convergence of fixed-point iterations to find the minimum number of steps required for the desired tolerance.
