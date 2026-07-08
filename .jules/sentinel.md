## 2026-07-08 - Hardcoded Credentials and IDOR in Payment Endpoints
**Vulnerability:** The application had hardcoded test credentials in the login view and relied on a client-provided `username` field in payment API payloads to identify which user profile to update (IDOR).

**Learning:** Trusting the frontend to identify the target user for sensitive operations allows any authenticated (or even unauthenticated) user to modify the state of other users by simply changing a JSON field.

**Prevention:** Always use the server-side session context (`request.user` in Django) to identify the target of a sensitive operation. Enforce authentication (`is_authenticated`) at the view level before processing sensitive business logic.
