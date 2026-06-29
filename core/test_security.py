from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')
        UserProfile.objects.get_or_create(user=self.user1)
        UserProfile.objects.get_or_create(user=self.user2)

    def test_idor_payment_submit_dummy(self):
        # user1 is logged in
        self.client.login(username='user1', password='password123')

        # user1 tries to upgrade user2's plan
        payload = {
            'plan': 'enterprise',
            'username': 'user2'
        }
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps(payload),
                                    content_type='application/json')

        self.assertEqual(response.status_code, 200)

        # Check if user2's plan was changed
        user2_profile = UserProfile.objects.get(user=self.user2)
        # If IDOR exists, this will be 'enterprise'
        # We want this to fail (i.e., user2's plan should still be 'standard' or it should have failed)
        self.assertNotEqual(user2_profile.plan, 'enterprise', "IDOR Vulnerability: user1 changed user2's plan!")

    def test_unauthenticated_access_sim_access(self):
        # No user logged in
        response = self.client.get('/api/sim/access/')
        # Currently it returns allowed=False but might create a user if session has ukbic_user
        # We want to ensure it doesn't leak info or allow unauthenticated users to do much.
        data = response.json()
        self.assertEqual(data.get('allowed'), False)

    def test_unauthenticated_payment_submit(self):
        # No user logged in
        payload = {
            'plan': 'enterprise',
            'username': 'user2'
        }
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps(payload),
                                    content_type='application/json')
        # If unauthenticated, it should probably return 401/403
        self.assertIn(response.status_code, [401, 403])
