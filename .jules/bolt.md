## 2025-05-14 - [Rayleigh-Plesset Simulation Loop Optimization]
**Learning:** High-frequency physics loops in the bubble dynamics simulation were a major bottleneck, executing 50,000 iterations per simulation. Replacing `Math.pow(x, 1/3)` with `Math.cbrt()`, hoisting constant calculations (like `(4/3)*PI`) outside the loop, and using reciprocal multiplication instead of division provided a massive performance gain. Additionally, reducing fixed-point iterations for the equilibrium radius from 20 to 7 maintained numerical stability (error < 1e-7) while further slicing execution time.
**Action:** Always profile high-frequency ODE loops in simulation templates. Use `Math.cbrt` for cubic roots and precompute loop-invariant constants. Verify numerical convergence when reducing solver iterations.

## 2025-05-14 - [Benchmarking Standalone vs Template JS]
**Learning:** Simulation logic is duplicated between `sim.html` and `ukbic_degas_sim5.html`. Optimizations must be applied to both to ensure performance parity.
**Action:** When optimizing core algorithms, search the codebase for similar standalone utility files to prevent performance regressions in non-Django environments.
