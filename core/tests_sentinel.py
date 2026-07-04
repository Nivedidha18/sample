from django.test import TestCase, Client
import json
from django.contrib.auth.models import User
from core.models import UserProfile

class SecurityTestCase(TestCase):
    def test_hardcoded_credentials_removed(self):
        # Test if hardcoded credentials NO LONGER work
        c = Client()
        response = c.post('/api/auth/login/',
                          data=json.dumps({"username": "admin", "password": "admin"}),
                          content_type='application/json')
        # Should be 401 now because admin/admin is no longer special-cased and not in DB
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.content)
        self.assertFalse(data['ok'])

    def test_idor_payment_submit_dummy_fixed(self):
        # Create a victim user
        victim = User.objects.create_user(username='victim', password='password123')
        UserProfile.objects.create(user=victim, plan='standard')

        # Create an attacker user
        attacker = User.objects.create_user(username='attacker', password='password456')
        UserProfile.objects.create(user=attacker, plan='standard')

        c = Client()
        c.login(username='attacker', password='password456')

        # Attacker tries to upgrade victim's plan by providing victim's username in payload
        # But our fix ignores the username in payload and uses request.user
        response = c.post('/payment/submit-dummy/',
                          data=json.dumps({"username": "victim", "plan": "enterprise"}),
                          content_type='application/json')

        self.assertEqual(response.status_code, 200)

        # Check if victim's plan was NOT upgraded
        victim_profile = UserProfile.objects.get(user=victim)
        self.assertEqual(victim_profile.plan, 'standard')

        # Check if attacker's plan WAS upgraded (because they are the authenticated user)
        attacker_profile = UserProfile.objects.get(user=attacker)
        self.assertEqual(attacker_profile.plan, 'enterprise')

    def test_unauthenticated_access_denied(self):
        c = Client()
        # Test sim_access
        response = c.get('/api/sim/access/')
        self.assertEqual(response.status_code, 401)

        # Test payment_submit_dummy
        response = c.post('/payment/submit-dummy/',
                          data=json.dumps({"plan": "enterprise"}),
                          content_type='application/json')
        self.assertEqual(response.status_code, 401)
