## 2025-05-22 - Hardcoded Credentials and IDOR in Payment Endpoints

**Vulnerability:** The `auth_login` view contained a hardcoded dictionary of test credentials that bypassed standard authentication and automatically reset passwords. Additionally, payment endpoints like `confirm_payment` and `payment_submit_dummy` were taking a `username` from the JSON payload to update user plans, allowing any authenticated user (or even unauthenticated users due to missing `@login_required`) to update any other user's subscription status (IDOR).

**Learning:** Testing shortcuts like hardcoded credentials and relying on client-provided identifiers for state changes are common sources of critical vulnerabilities. The application also lacked consistent use of `@login_required` on sensitive POST endpoints.

**Prevention:** Always use Django's built-in `authenticate()` and `login()` functions without bypasses. For any operation affecting a user's state, prioritize `request.user` over any ID provided in the request body. Enforce authentication on all state-changing endpoints using `@login_required`.
