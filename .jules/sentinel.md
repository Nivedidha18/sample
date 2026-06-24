# Sentinel Security Journal

## 2025-05-15 - Insecure Direct Object Reference (IDOR) in Payment and Access Endpoints
**Vulnerability:** Several API endpoints (`sim_access`, `confirm_payment`, `payment_submit_dummy`) relied on a client-provided `username` field or a session-stored string to determine which user's profile to access or modify. This allowed an attacker to manipulate another user's subscription plan by simply providing their username in a POST request or manipulating session data.

**Learning:** Relying on client-provided identifiers for authorization is a classic IDOR vulnerability. Even when using sessions, storing the "current user" as a simple string that can be decoupled from the actual authenticated `request.user` creates a gap where authorization can be bypassed.

**Prevention:** Always use the authenticated `request.user` object provided by the web framework as the source of truth for "the current user". Avoid passing user identifiers in request bodies for operations that should only affect the requester. Ensure all security-sensitive endpoints explicitly check `is_authenticated` and return appropriate JSON error codes (e.g., 401) rather than relying on global redirects to HTML login pages for API calls.
