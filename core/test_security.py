from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityTestCase(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')
        # Ensure profiles exist
        UserProfile.objects.get_or_create(user=self.user1)
        UserProfile.objects.get_or_create(user=self.user2)
        self.client = Client()

    def test_idor_payment_submit_dummy(self):
        # user1 is logged in
        self.client.login(username='user1', password='password123')

        # user1 tries to change user2's plan
        payload = {
            'plan': 'enterprise',
            'username': 'user2'
        }
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps(payload),
                                    content_type='application/json')

        # Now it should either fail or update user1's plan, NOT user2's
        user2_profile = UserProfile.objects.get(user=self.user2)
        self.assertNotEqual(user2_profile.plan, 'enterprise', "IDOR Vulnerability: user1 changed user2's plan")

        # In my fix, it updates the authenticated user's plan
        user1_profile = UserProfile.objects.get(user=self.user1)
        self.assertEqual(user1_profile.plan, 'enterprise')

    def test_auth_bypass_payment_submit_dummy(self):
        # No one is logged in
        payload = {
            'plan': 'enterprise',
            'username': 'user1'
        }
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps(payload),
                                    content_type='application/json')

        # Should return 401
        self.assertEqual(response.status_code, 401)

        user1_profile = UserProfile.objects.get(user=self.user1)
        self.assertNotEqual(user1_profile.plan, 'enterprise', "Auth Bypass: Unauthenticated user changed user1's plan")

    def test_hardcoded_credentials_removed(self):
        # Try to login with admin:admin which was previously hardcoded
        payload = {
            'username': 'admin',
            'password': 'admin'
        }
        response = self.client.post('/api/auth/login/',
                                    data=json.dumps(payload),
                                    content_type='application/json')

        # Should return 401 because admin user doesn't exist in test DB (unless created)
        # and even if it existed, standard auth would fail if password is not 'admin'
        self.assertEqual(response.status_code, 401)
