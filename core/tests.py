from django.test import TestCase
from django.urls import reverse

class AccessibilityTest(TestCase):
    def test_sim_page_accessibility_attributes(self):
        response = self.client.get(reverse('sim'))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()

        # Check for block labels
        self.assertIn('display: block;', content)
        self.assertIn('class="param-label" for="p-vessel"', content)

        # Check for aria labels and live regions
        self.assertIn('aria-live="polite"', content)
        self.assertIn('aria-label="Close"', content)

        # Check for login form labels
        self.assertIn('for="login-user"', content)
        self.assertIn('for="login-pass"', content)
