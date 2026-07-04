from django.test import TestCase
from django.urls import reverse

class SimulationViewTests(TestCase):
    def test_sim_page_renders(self):
        """Verify the simulation page loads correctly."""
        response = self.client.get(reverse('sim'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-live="polite"')
        self.assertContains(response, 'aria-label="Close"')
        self.assertContains(response, 'inputmode="numeric"')
        self.assertContains(response, 'for="p-vessel"')
