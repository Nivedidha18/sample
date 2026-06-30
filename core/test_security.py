from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from core.models import UserProfile
import json

User = get_user_model()

class IDORFixTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.attacker = User.objects.create_user(username='attacker', password='password')
        self.victim = User.objects.create_user(username='victim', password='password')

        # Initial plans
        UserProfile.objects.create(user=self.attacker, plan='standard')
        UserProfile.objects.create(user=self.victim, plan='standard')

    def test_idor_payment_submit_dummy_fixed(self):
        # Authenticate as attacker
        self.client.login(username='attacker', password='password')

        # Attacker tries to upgrade victim's plan by providing victim's username (even though it's now ignored)
        payload = {
            "username": "victim",
            "plan": "enterprise"
        }

        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        # The request should succeed but it should apply to 'attacker', not 'victim'
        self.assertEqual(response.status_code, 200)

        # Verify victim's plan remains unchanged
        self.victim.profile.refresh_from_db()
        self.assertEqual(self.victim.profile.plan, 'standard')

        # Verify attacker's plan WAS updated (since it's their own request)
        self.attacker.profile.refresh_from_db()
        self.assertEqual(self.attacker.profile.plan, 'enterprise')

        print("IDOR fix confirmed: Attack against victim failed, but self-upgrade worked.")

    def test_unauthenticated_access_denied(self):
        # Logout
        self.client.logout()

        payload = {"plan": "enterprise"}
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        # Should be unauthorized
        self.assertEqual(response.status_code, 401)
        print("Authentication enforcement confirmed for payment_submit_dummy.")

    def test_sim_access_authenticated(self):
        self.client.login(username='attacker', password='password')
        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['allowed'])
        print("sim_access works for authenticated users.")

    def test_sim_access_unauthenticated(self):
        self.client.logout()
        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 401)
        print("sim_access denied for unauthenticated users.")
