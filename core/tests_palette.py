from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

class SimPageAccessibilityTest(TestCase):
    def test_sim_page_status(self):
        response = self.client.get(reverse('sim'))
        self.assertEqual(response.status_code, 200)

    def test_sim_page_navbar_presence(self):
        response = self.client.get(reverse('sim'))
        self.assertContains(response, 'id="navbar"')
        self.assertContains(response, 'aria-label="Main Navigation"')
        self.assertContains(response, 'id="nav-user-label"')
        self.assertContains(response, 'id="nav-logout"')
        self.assertContains(response, 'aria-label="Sign out of your account"')

    def test_sim_page_bottom_nav_accessibility(self):
        response = self.client.get(reverse('sim'))
        self.assertContains(response, 'aria-label="Quick Access Navigation"')
