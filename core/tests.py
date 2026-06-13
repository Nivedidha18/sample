from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user_helen = User.objects.create_user(username='helen', password='walker')
        self.user_attacker = User.objects.create_user(username='attacker', password='password123')
        UserProfile.objects.get_or_create(user=self.user_helen)
        UserProfile.objects.get_or_create(user=self.user_attacker)

    def test_hardcoded_credentials_removed(self):
        """Verify that hardcoded credentials no longer work."""
        # Using hardcoded 'admin' which doesn't exist in DB
        response = self.client.post('/api/auth/login/',
                                    data=json.dumps({'username': 'admin', 'password': 'admin'}),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 401)
        self.assertFalse(User.objects.filter(username='admin').exists())

    def test_payment_submit_dummy_no_idor(self):
        """Verify that one user CANNOT change another user's plan via IDOR."""
        # Log in as attacker
        self.client.login(username='attacker', password='password123')

        # Attacker tries to upgrade Helen's plan
        payload = {
            'plan': 'enterprise',
            'username': 'helen'
        }
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps(payload),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 200)

        # Helen's plan should NOT be enterprise
        helen_profile = UserProfile.objects.get(user=self.user_helen)
        self.assertNotEqual(helen_profile.plan, 'enterprise')

        # Attacker's plan should be enterprise (because they called it)
        attacker_profile = UserProfile.objects.get(user=self.user_attacker)
        self.assertEqual(attacker_profile.plan, 'enterprise')

    def test_payment_submit_dummy_requires_auth(self):
        """Verify that payment_submit_dummy requires authentication."""
        # Not logged in
        payload = {
            'plan': 'professional',
            'username': 'helen'
        }
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps(payload),
                                    content_type='application/json')
        # Django's login_required redirects to LOGIN_URL which defaults to /accounts/login/
        self.assertEqual(response.status_code, 302)
