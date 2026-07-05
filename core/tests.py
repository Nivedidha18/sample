from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User

class SimulationViewTests(TestCase):
    def test_sim_page_loads(self):
        """Verify the simulation page loads correctly."""
        response = self.client.get(reverse('sim'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'UKBIC — De-Gas Simulation Platform')

class AccessibilityTest(TestCase):
    def test_labels_present(self):
        """Verify that essential accessibility labels and attributes are present."""
        response = self.client.get(reverse('sim'))
        # Check for semantic labels
        self.assertContains(response, '<label for="login-user">')
        self.assertContains(response, '<label for="login-pass">')
        self.assertContains(response, 'aria-label="Close"')
        self.assertContains(response, 'aria-live="polite"')
        self.assertContains(response, 'inputmode="numeric"')
        self.assertContains(response, 'display: block')
