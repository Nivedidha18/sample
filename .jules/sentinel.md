# Sentinel's Journal - Critical Security Learnings

## 2025-05-15 - Broken Access Control via Client-Provided User Identifiers
**Vulnerability:** Several state-changing endpoints (`sim_access`, `confirm_payment`, `payment_submit_dummy`) relied on a `username` field in the request payload or a custom session variable (`ukbic_user`) to identify the user for profile updates and access checks, rather than the authenticated `request.user`. This allowed an authenticated user to perform actions on behalf of other users (IDOR).
**Learning:** Hybrid authentication schemes (where standard Django sessions are mixed with custom, client-provided user identifiers) frequently introduce IDOR vulnerabilities if the server trusts the client's assertion of identity over the session's identity.
**Prevention:** Always prioritize `request.user` provided by the authentication middleware for all authorization decisions and profile lookups. Never trust user-provided identifiers for sensitive operations if a session context is available.
