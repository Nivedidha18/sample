## 2025-06-17 - IDOR in Payment and Access Endpoints
**Vulnerability:** Endpoints `confirm_payment`, `payment_submit_dummy`, and `sim_access` used client-provided `username` fields to identify users and update their subscription plans, instead of relying on the authenticated session.
**Learning:** Even when using Django's session framework, explicitly trusting client-side identifiers in POST payloads or session keys without verifying `request.user.is_authenticated` leads to Insecure Direct Object Reference (IDOR).
**Prevention:** Always use `@login_required` on sensitive endpoints and prefer `request.user` over any client-supplied user identifiers.
