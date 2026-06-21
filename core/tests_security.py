import json
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from core.models import UserProfile

class SecurityIDORTest(TestCase):
    def setUp(self):
        self.User = get_user_model()
        self.user_a = self.User.objects.create_user(username='user_a', password='password_a')
        self.user_b = self.User.objects.create_user(username='user_b', password='password_b')
        self.client = Client()

    def test_sim_access_isolation(self):
        """Test that sim_access returns 401 for unauthenticated and correctly identifies the logged-in user."""
        # Unauthenticated
        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 401)

        # Authenticated as user_a
        self.client.login(username='user_a', password='password_a')
        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['plan'], 'standard')

        # Verify profile was created for user_a
        self.assertTrue(UserProfile.objects.filter(user=self.user_a).exists())

    def test_payment_dummy_isolation(self):
        """Test that payment_submit_dummy is isolated to the authenticated user."""
        self.client.login(username='user_a', password='password_a')

        # Attempt to upgrade user_b's plan
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps({'plan': 'enterprise', 'username': 'user_b'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)

        # user_a should be enterprise
        profile_a = UserProfile.objects.get(user=self.user_a)
        self.assertEqual(profile_a.plan, 'enterprise')

        # user_b should NOT be enterprise (should not even have a profile unless one existed)
        self.assertFalse(UserProfile.objects.filter(user=self.user_b).exists())
