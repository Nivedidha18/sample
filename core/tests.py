from django.test import TestCase
from django.urls import reverse

class SimTemplateTest(TestCase):
    def test_sim_page_renders(self):
        response = self.client.get(reverse('sim'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'label for="login-user"')
        self.assertContains(response, 'label class="param-label" for="p-vessel"')
        self.assertContains(response, 'aria-label="Close"')
        self.assertContains(response, 'aria-hidden="true"')
