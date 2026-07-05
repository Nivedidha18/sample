from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityTest(TestCase):
    def setUp(self):
        self.victim = User.objects.create_user(username='victim', password='password123')
        UserProfile.objects.create(user=self.victim, plan=UserProfile.PLAN_STANDARD)

        self.attacker = User.objects.create_user(username='attacker', password='password456')
        UserProfile.objects.create(user=self.attacker, plan=UserProfile.PLAN_STANDARD)

    def test_auth_login_backdoor_removed(self):
        # Attempt to login with backdoor credentials
        response = self.client.post(
            '/api/auth/login/',
            data=json.dumps({
                'username': 'admin',
                'password': 'admin'
            }),
            content_type='application/json'
        )
        # Should now return 401 or 400 (if user doesn't exist)
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.content)
        self.assertFalse(data['ok'])

    def test_payment_submit_dummy_unauthenticated(self):
        # Attacker tries to upgrade victim without being logged in
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps({
                'plan': UserProfile.PLAN_ENTERPRISE,
                'username': 'victim'
            }),
            content_type='application/json'
        )
        # Should now return 401
        self.assertEqual(response.status_code, 401)

        # Verify victim's plan NOT updated
        self.victim.refresh_from_db()
        self.assertEqual(self.victim.profile.plan, UserProfile.PLAN_STANDARD)

    def test_payment_submit_dummy_idor_prevention(self):
        # Attacker logs in
        self.client.login(username='attacker', password='password456')

        # Attacker tries to upgrade victim's plan by passing victim's username
        # The new code ignores the username and uses request.user
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps({
                'plan': UserProfile.PLAN_ENTERPRISE,
                'username': 'victim'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)

        # Verify victim's plan NOT updated
        self.victim.refresh_from_db()
        self.assertEqual(self.victim.profile.plan, UserProfile.PLAN_STANDARD)

        # Verify attacker's plan IS updated (since they were the authenticated user)
        self.attacker.refresh_from_db()
        self.assertEqual(self.attacker.profile.plan, UserProfile.PLAN_ENTERPRISE)

    def test_sim_access_unauthenticated(self):
        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.content)
        self.assertFalse(data['allowed'])
