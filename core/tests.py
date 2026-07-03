from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='victim', password='password123')
        self.attacker = User.objects.create_user(username='attacker', password='password123')
        self.client = Client()

    def test_idor_payment_submit_dummy_prevented(self):
        # Verify initial plan
        profile, _ = UserProfile.objects.get_or_create(user=self.user)
        self.assertEqual(profile.plan, UserProfile.PLAN_STANDARD)

        # Attacker logs in
        self.client.login(username='attacker', password='password123')

        # Attacker attempts to upgrade victim's plan by providing victim's username
        # (Though we removed 'username' from the code, let's see what happens if someone sends it)
        payload = {
            "username": "victim",
            "plan": UserProfile.PLAN_ENTERPRISE
        }
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)

        # Verify victim's plan was NOT upgraded
        profile.refresh_from_db()
        self.assertEqual(profile.plan, UserProfile.PLAN_STANDARD)

        # Verify attacker's plan WAS upgraded (since it used request.user)
        attacker_profile = UserProfile.objects.get(user=self.attacker)
        self.assertEqual(attacker_profile.plan, UserProfile.PLAN_ENTERPRISE)

    def test_unauthenticated_access_blocked(self):
        # Accessing sim_access without login should return 401
        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 401)

        # Accessing payment without login should return 401
        response = self.client.post('/payment/submit-dummy/', data='{}', content_type='application/json')
        self.assertEqual(response.status_code, 401)

    def test_hardcoded_credentials_removed(self):
        # Test the back door - should now fail because we removed it and didn't set password 'admin' for user 'admin'
        # Actually, even if we created the user, authenticate() would fail if we don't set the password.
        payload = {
            "username": "admin",
            "password": "admin"
        }
        response = self.client.post(
            '/api/auth/login/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)
        self.assertFalse(response.json()['ok'])
