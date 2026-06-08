## 2025-05-20 - [CRITICAL] Removal of Hardcoded Admin Credentials
**Vulnerability:** The `auth_login` view contained a hardcoded dictionary of credentials (`admin:admin`, `helen:walker`, `andrew:robinson`) that bypassed Django's standard authentication system and automatically created or updated database users with insecure passwords.
**Learning:** Development-time "shortcuts" for testing can easily leak into production code, creating severe backdoors. The logic even performed state-changing operations (user creation/password updates) during a login attempt.
**Prevention:** Always use standard authentication frameworks (like Django's `authenticate()` and `login()`) and manage test data via migrations, fixtures, or management commands rather than embedding it in application logic.
