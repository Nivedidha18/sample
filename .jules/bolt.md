## 2025-05-15 - [Optimize physics simulation loop]
**Learning:** Hoisting constants and replacing `Math.pow` with direct multiplication or `Math.cbrt` in high-frequency loops significantly reduces overhead. Reducing equilibrium iterations from 20 to 7 maintained $10^{-11}$ accuracy while providing a substantial speedup.
**Action:** Always check math-heavy loops for constant hoisting and use cheaper math operations where possible.
