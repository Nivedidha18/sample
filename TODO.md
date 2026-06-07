# Task: Degas simulation server-side lock/unlock (dummy payment) + transparent unlock

- [x] Implement Django models (UserProfile) and ensure they exist in `core/models.py`.

- [x] Add backend endpoints in `core/views.py`:

  - [ ] `/auth/login/` to authenticate and start Django session.
  - [ ] `/api/sim/access/` to return current user plan + whether simulation is allowed.
  - [ ] `/payment/submit-dummy/` to accept first-time card details (dummy) and create unlock state.
  - [ ] `/payment/return/` handler to simulate Stripe “return” (transparent unlock).

- [ ] Add routes in `config/urls.py` for all endpoints.
- [ ] Update frontend (`ukbic_degas_sim5.html`) to:
  - [ ] Replace hardcoded JS login with calls to `/auth/login/`.
  - [ ] Before enabling Run Simulation, call `/api/sim/access/`.
  - [ ] If locked, show dummy payment modal, submit to `/payment/submit-dummy/`, then handle `/payment/return/`.
- [ ] Add server-side enforcement: `/sim/` should render locked UI for non-allowed plan OR block Run Simulation call via API.
- [ ] Run migrations and test end-to-end in browser.
