from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.victim = User.objects.create_user(username='victim', password='password')
        self.attacker = User.objects.create_user(username='attacker', password='password')
        UserProfile.objects.get_or_create(user=self.victim)
        UserProfile.objects.get_or_create(user=self.attacker)

    def test_idor_payment_submit_dummy_fixed(self):
        # Attacker is logged in
        self.client.login(username='attacker', password='password')

        # Attacker tries to change victim's plan by providing victim's username
        # The backend should now ignore the provided username and use 'attacker' from session
        payload = {
            'plan': 'enterprise',
            'username': 'victim'
        }
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps(payload),
                                    content_type='application/json')

        self.assertEqual(response.status_code, 200)

        # Check if victim's plan was NOT changed
        victim_profile = UserProfile.objects.get(user=self.victim)
        self.assertEqual(victim_profile.plan, 'standard', "IDOR Vulnerability: Attacker changed victim's plan!")

        # Check if attacker's plan WAS changed instead
        attacker_profile = UserProfile.objects.get(user=self.attacker)
        self.assertEqual(attacker_profile.plan, 'enterprise')

    def test_unauthenticated_access_denied(self):
        endpoints = [
            ('/api/sim/access/', 'GET'),
            ('/payment/create-intent/', 'POST'),
            ('/payment/confirm/', 'POST'),
            ('/payment/submit-dummy/', 'POST'),
        ]

        for url, method in endpoints:
            if method == 'GET':
                response = self.client.get(url)
            else:
                response = self.client.post(url, data=json.dumps({}), content_type='application/json')

            self.assertEqual(response.status_code, 401, f"Endpoint {url} should require authentication")
