## 2025-05-15 - [IDOR in Payment/Access Endpoints]
**Vulnerability:** IDOR (Insecure Direct Object Reference) and authentication bypass in `sim_access`, `confirm_payment`, and `payment_submit_dummy`. Endpoints were trusting `username` provided in the request payload or session without verifying it matched the authenticated user.
**Learning:** Legacy frontend integration often relies on passing identifiers like `username` in payloads, which can easily be manipulated if the backend doesn't strictly enforce `request.user`.
**Prevention:** Always use `request.user` for security-sensitive operations and enforce `@login_required` on all state-changing or data-accessing endpoints. Avoid relying on identifiers passed from the client for the current user's identity.
