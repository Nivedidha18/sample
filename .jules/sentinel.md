## 2025-05-15 - Hardcoded Credentials and IDOR in Payment Endpoints
**Vulnerability:** Hardcoded "test" credentials (admin/admin, etc.) allowed full system access. Sensitive endpoints (sim_access, confirm_payment) accepted a 'username' parameter in the payload, allowing users to manipulate other users' data (IDOR).
**Learning:** Development-time "backdoors" and relying on client-provided identifiers for authorization are common entry points for attackers. The application was trusting the 'username' provided in JSON payloads instead of the server-side session.
**Prevention:** Strictly enforce 'request.user' context for all sensitive operations. Remove all hardcoded credentials and ensure authentication is required on all non-public endpoints.
