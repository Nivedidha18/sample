import json
from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile

class SecurityTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='victim', password='password123')
        self.attacker = User.objects.create_user(username='attacker', password='password123')
        self.client = Client()

    def test_payment_submit_dummy_unauthenticated(self):
        """Test that unauthenticated users cannot use payment_submit_dummy."""
        payload = {"plan": UserProfile.PLAN_ENTERPRISE}
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)

    def test_payment_submit_dummy_authenticated_idor_attempt(self):
        """Test that an authenticated user can only upgrade their own plan."""
        # Authenticate as attacker
        self.client.login(username='attacker', password='password123')

        # Victim starts with standard plan
        victim_profile, _ = UserProfile.objects.get_or_create(user=self.user)
        self.assertEqual(victim_profile.plan, UserProfile.PLAN_STANDARD)

        # Attacker tries to upgrade victim, but payload username should be ignored
        payload = {
            "plan": UserProfile.PLAN_ENTERPRISE,
            "username": "victim"
        }
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)

        # Check that attacker's plan was upgraded, not victim's
        attacker_profile = UserProfile.objects.get(user=self.attacker)
        self.assertEqual(attacker_profile.plan, UserProfile.PLAN_ENTERPRISE)

        victim_profile.refresh_from_db()
        self.assertEqual(victim_profile.plan, UserProfile.PLAN_STANDARD)

    def test_sim_access_unauthenticated(self):
        """Test that unauthenticated users get 401 from sim_access."""
        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 401)
