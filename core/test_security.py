from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='user1', password='password')
        self.user2 = User.objects.create_user(username='user2', password='password')
        self.profile1 = UserProfile.objects.get_or_create(user=self.user1)[0]
        self.profile2 = UserProfile.objects.get_or_create(user=self.user2)[0]

    def test_sim_access_unauthenticated(self):
        """Test that sim_access returns 401 for unauthenticated requests."""
        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.content)
        self.assertEqual(data['allowed'], False)

    def test_sim_access_authenticated(self):
        """Test that sim_access identifies the user correctly from the session."""
        self.client.login(username='user1', password='password')
        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertEqual(data['allowed'], True)
        self.assertEqual(data['plan'], self.profile1.plan)

    def test_idor_payment_submit_dummy(self):
        """Test that payment_submit_dummy uses authenticated user, not payload username."""
        self.client.login(username='user1', password='password')

        # User 1 tries to update User 2's plan by providing user2 in some hypothetical field
        # (Though we removed it from the view, let's ensure it doesn't use it if provided)
        payload = {
            'plan': 'enterprise',
            'username': 'user2'
        }
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)

        # Verify user1's plan was updated
        self.profile1.refresh_from_db()
        self.assertEqual(self.profile1.plan, 'enterprise')

        # Verify user2's plan was NOT updated
        self.profile2.refresh_from_db()
        self.assertNotEqual(self.profile2.plan, 'enterprise')

    def test_unauthenticated_post_endpoints(self):
        """Test that POST endpoints return 401 for unauthenticated requests."""
        endpoints = [
            '/payment/submit-dummy/',
            '/payment/confirm/',
            '/payment/create-intent/',
        ]

        for url in endpoints:
            response = self.client.post(url, data='{}', content_type='application/json')
            self.assertEqual(response.status_code, 401, f"Endpoint {url} did not return 401")
