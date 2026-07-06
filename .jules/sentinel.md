## 2025-05-22 - IDOR and Insecure Plan Enforcement
**Vulnerability:** Critical Insecure Direct Object Reference (IDOR) and missing server-side authentication on payment and simulation access endpoints. The application relied on client-provided `username` strings in JSON payloads to identify users, allowing any authenticated (or sometimes unauthenticated) user to modify other users' subscription plans or access restricted simulation data.

**Learning:** Trusting client-provided identifiers for session-bound operations is a fundamental security failure. Additionally, front-end "locking" of UI elements without corresponding back-end enforcement (e.g., the `standard` plan could originally access the simulation if the UI was manually manipulated) creates a false sense of security.

**Prevention:**
1. Always use `request.user` from the server-side session context instead of client-provided user IDs.
2. Implement robust server-side checks for subscription tiers (e.g., checking `user.userprofile.plan`) before returning sensitive data or allowing access to core features.
3. Harden frontend JS with null-checks to ensure that security-related UI transitions (like hiding/showing the app page) don't crash the script if certain elements (like navbars) are missing in specific template contexts.
