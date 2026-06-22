from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityIDORTest(TestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(username='user_a', password='password')
        self.user_b = User.objects.create_user(username='user_b', password='password')
        UserProfile.objects.get_or_create(user=self.user_a, plan='standard')
        UserProfile.objects.get_or_create(user=self.user_b, plan='standard')
        self.client_a = Client()
        self.client_a.login(username='user_a', password='password')

    def test_payment_submit_dummy_idor(self):
        # User A tries to upgrade User B's plan
        payload = {
            'plan': 'enterprise',
            'username': 'user_b'
        }
        response = self.client_a.post('/payment/submit-dummy/',
                                    data=json.dumps(payload),
                                    content_type='application/json')

        self.user_b.refresh_from_db()
        # If the vulnerability exists, user_b's plan will be 'enterprise'
        # It SHOULD remain 'standard' or the request should be rejected/ignored for other users
        self.assertEqual(self.user_b.profile.plan, 'standard', "User A was able to change User B's plan!")

    def test_sim_access_idor(self):
        # sim_access uses 'ukbic_user' from session if available
        session = self.client_a.session
        session['ukbic_user'] = 'user_b'
        session.save()

        response = self.client_a.get('/api/sim/access/')
        data = response.json()

        # It should probably return info for user_a (the authenticated user)
        # or at least not allow session-based impersonation if it contradicts auth
        # Current implementation favors session['ukbic_user']
        # username = request.session.get('ukbic_user')
        # if not username and request.user.is_authenticated:
        #    username = request.user.username

        # In a secure app, it should strictly use request.user.username if authenticated
        self.assertEqual(data.get('plan'), self.user_a.profile.plan)
