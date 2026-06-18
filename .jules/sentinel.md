## 2026-06-18 - IDOR Vulnerability in Payment Endpoints
**Vulnerability:** IDOR (Insecure Direct Object Reference) in `confirm_payment`, `payment_submit_dummy`, and `sim_access` views.
**Learning:** The application was trusting a `username` field provided in the JSON payload or session without verifying it against the authenticated user (`request.user`). This allowed any authenticated user to modify the subscription plan of any other user by simply changing the username in the request.
**Prevention:** Always prioritize `request.user` for any operation involving user-specific data or state changes. Enforce authentication using `@login_required` on all sensitive endpoints and avoid accepting user identifiers in request payloads if they are intended to represent the current requester.
