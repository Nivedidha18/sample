# Palette's Journal - Critical UX/Accessibility Learnings

This journal documents critical UX and accessibility learnings specific to the UKBIC De-Gas Simulation Platform.

## 2026-06-22 - Persistence of Simulation Results
**Learning:** Users expect simulation results to persist across page navigations within a session, especially when there is a dedicated "Compare Results" page. Without persistence, the "Compare Results" page feels broken or empty.
**Action:** Always implement local persistence (e.g., `localStorage`) for simulation results that are intended for comparison or future reference.
