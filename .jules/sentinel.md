## 2026-06-16 - IDOR in Payment Endpoints
**Vulnerability:** The `confirm_payment` and `payment_submit_dummy` endpoints used a `username` provided in the JSON payload to identify which user's plan to update, instead of using the authenticated user from the session. This allowed any authenticated user to update the subscription plan of any other user if they knew their username.
**Learning:** Even with authentication, relying on client-provided identifiers for sensitive operations like plan updates creates IDOR (Insecure Direct Object Reference) vulnerabilities.
**Prevention:** Always use `request.user` for sensitive operations in Django views, and ensure the view is protected by `@login_required` or similar authentication checks.
