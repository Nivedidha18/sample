import json
from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile

class SecurityTestCase(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')
        self.client = Client()

    def test_idor_payment_submit_dummy_fixed(self):
        """Test that user1 CANNOT upgrade user2's plan (IDOR fix)."""
        # Ensure user2 starts with standard plan
        profile2, _ = UserProfile.objects.get_or_create(user=self.user2)
        self.assertEqual(profile2.plan, UserProfile.PLAN_STANDARD)

        # Ensure user1 starts with standard plan
        profile1, _ = UserProfile.objects.get_or_create(user=self.user1)
        self.assertEqual(profile1.plan, UserProfile.PLAN_STANDARD)

        # Log in as user1
        self.client.login(username='user1', password='password123')

        # Send request to upgrade user2's plan (malicious)
        payload = {
            'username': 'user2',
            'plan': UserProfile.PLAN_ENTERPRISE
        }
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)

        # Verify user2's plan was NOT upgraded
        profile2.refresh_from_db()
        self.assertEqual(profile2.plan, UserProfile.PLAN_STANDARD)

        # Verify user1's plan was upgraded instead (it affects the logged in user)
        profile1.refresh_from_db()
        self.assertEqual(profile1.plan, UserProfile.PLAN_ENTERPRISE)

    def test_unauthenticated_payment_submit_dummy_fixed(self):
        """Test that an unauthenticated user CANNOT upgrade any user's plan."""
        # NO LOGIN

        # Send request to upgrade user2's plan
        payload = {
            'username': 'user2',
            'plan': UserProfile.PLAN_PROFESSIONAL
        }
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        # Should redirect to login or return 302/403
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    def test_all_endpoints_protected(self):
        """Verify that all sensitive endpoints now require authentication."""
        endpoints = [
            ('/api/sim/access/', 'GET'),
            ('/payment/create-intent/', 'POST'),
            ('/payment/confirm/', 'POST'),
            ('/payment/submit-dummy/', 'POST'),
            ('/payment/return/', 'POST'),
        ]

        for url, method in endpoints:
            self.client.logout()
            if method == 'GET':
                response = self.client.get(url)
            else:
                response = self.client.post(url, data='{}', content_type='application/json')

            self.assertEqual(response.status_code, 302, f"Endpoint {url} ({method}) did not redirect to login.")
