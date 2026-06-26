## 2026-06-26 - IDOR in payment and access endpoints
**Vulnerability:** User-provided 'username' in API payloads and insecure session variables were used to authorize actions and retrieve data, allowing authenticated users to impersonate others (IDOR).
**Learning:** Relying on client-provided identifiers or parallel session tracking (e.g., 'ukbic_user') for authorization is inherently insecure. Django's 'request.user' should be the single source of truth for identity in authenticated views.
**Prevention:** Always enforce authentication and use 'request.user' to scope database queries and updates. Avoid passing user identifiers from the frontend if the server can determine identity from the session.
