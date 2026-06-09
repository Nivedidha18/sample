from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.victim = User.objects.create_user(username='victim', password='password123')
        self.attacker = User.objects.create_user(username='attacker', password='password123')
        UserProfile.objects.get_or_create(user=self.victim)
        UserProfile.objects.get_or_create(user=self.attacker)

    def test_idor_payment_submit_dummy(self):
        """Test that an attacker cannot update another user's plan via payment_submit_dummy."""
        # Log in as attacker
        self.client.login(username='attacker', password='password123')

        # Try to update victim's plan
        payload = {
            'plan': 'enterprise',
            'username': 'victim'
        }
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)

        # Check victim's plan - currently it WILL be enterprise due to the bug
        self.victim.refresh_from_db()
        # If the vulnerability exists, this will FAIL (i.e., it will be enterprise)
        # We want to ensure it stays 'standard'
        self.assertNotEqual(self.victim.profile.plan, 'enterprise', "Vulnerability: Attacker changed victim's plan!")

    def test_auth_bypass_payment_submit_dummy(self):
        """Test that an unauthenticated user cannot update any user's plan."""
        # No login
        payload = {
            'plan': 'enterprise',
            'username': 'victim'
        }
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        # Currently it returns 200 and updates the plan because it only checks if 'username' is in payload
        self.victim.refresh_from_db()
        self.assertNotEqual(self.victim.profile.plan, 'enterprise', "Vulnerability: Unauthenticated user changed victim's plan!")
