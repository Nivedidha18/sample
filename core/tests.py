from django.test import TestCase, Client
from django.urls import reverse

class AccessibilityTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.sim_url = reverse('sim')

    def test_simulation_page_accessibility(self):
        """Test for basic accessibility elements on the simulation page."""
        response = self.client.get(self.sim_url)
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()

        # Check for semantic labels
        self.assertIn('<label class="param-label" for="p-vessel">', content)
        self.assertIn('<label class="param-label" for="p-vol">', content)
        self.assertIn('<label class="param-label" for="p-rho">', content)

        # Check for ARIA attributes
        self.assertIn('aria-label="Close"', content)
        self.assertIn('aria-live="polite"', content)

        # Check login form labels
        self.assertIn('<label for="login-user">', content)
        self.assertIn('<label for="login-pass">', content)
