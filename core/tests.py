from django.test import TestCase
from django.urls import reverse

class AccessibilityTest(TestCase):
    def test_sim_page_accessibility_features(self):
        """Verify that the simulation page contains key accessibility features."""
        response = self.client.get(reverse('sim'))
        self.assertEqual(response.status_code, 200)

        # Verify semantic labels for simulation parameters
        self.assertContains(response, '<label class="param-label" for="p-vessel">')
        self.assertContains(response, '<label class="param-label" for="p-vol">')
        self.assertContains(response, '<label class="param-label" for="p-rho">')

        # Verify login form labels
        self.assertContains(response, '<label for="login-user">Username</label>')
        self.assertContains(response, '<label for="login-pass">Password</label>')

        # Verify payment modal accessibility
        self.assertContains(response, '<label class="payment-form-label" for="card-name">Cardholder Name</label>')
        self.assertContains(response, 'aria-label="Close"')

        # Verify ARIA live region for results
        self.assertContains(response, 'id="sim-output" aria-live="polite"')

        # Verify CSS for labels
        self.assertContains(response, '.param-label {')
        self.assertContains(response, 'display: block;')
