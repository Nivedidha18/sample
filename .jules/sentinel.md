## 2026-07-01 - IDOR and Authentication Bypass in Payment Endpoints
**Vulnerability:** Sensitive endpoints (`sim_access`, `confirm_payment`, `payment_submit_dummy`) were using client-provided `username` fields or insecure session variables to identify users, allowing one user to upgrade another's subscription (IDOR). Additionally, `create_payment_intent` lacked authentication checks.

**Learning:** The application appeared to have been ported from a standalone HTML prototype where user identification was handled manually on the frontend. When integrated with Django, these patterns persisted, leading to a mismatch between Django's session authentication and the application's manual user tracking.

**Prevention:** Always use `request.user` as the sole source of truth for user identity in authenticated Django views. Enforce `request.user.is_authenticated` at the beginning of sensitive API endpoints and return 401 Unauthorized for anonymous requests to ensure frontend `fetch` logic handles them correctly.
