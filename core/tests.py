from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from core.models import UserProfile
import json

User = get_user_model()

class SecurityTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='alice', password='password123')
        self.user2 = User.objects.create_user(username='bob', password='password123')
        self.client = Client()

    def test_idor_payment_submit_dummy_fixed(self):
        # Alice is logged in
        self.client.login(username='alice', password='password123')

        # Ensure profiles exist
        UserProfile.objects.get_or_create(user=self.user1)
        UserProfile.objects.get_or_create(user=self.user2)

        # Alice tries to update Bob's plan by sending 'bob' in payload
        payload = {
            'plan': UserProfile.PLAN_ENTERPRISE,
            'username': 'bob'
        }

        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)

        # Verify Bob's plan was NOT updated
        bob_profile = UserProfile.objects.get(user=self.user2)
        self.assertEqual(bob_profile.plan, UserProfile.PLAN_STANDARD)

        # Verify Alice's plan WAS updated (since she was the requester)
        alice_profile = UserProfile.objects.get(user=self.user1)
        self.assertEqual(alice_profile.plan, UserProfile.PLAN_ENTERPRISE)

    def test_unauthenticated_payment_submit_dummy(self):
        # No one is logged in
        payload = {
            'plan': UserProfile.PLAN_ENTERPRISE,
            'username': 'alice'
        }

        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        # Should redirect to login or return 403/302 depending on @login_required behavior with JSON
        # Standard Django @login_required redirects (302)
        self.assertEqual(response.status_code, 302)

    def test_idor_sim_access_fixed(self):
        # Alice is logged in
        self.client.login(username='alice', password='password123')

        # Ensure profile exists
        UserProfile.objects.get_or_create(user=self.user1)

        # Let's set the session username to bob (trying to trick it)
        session = self.client.session
        session['ukbic_user'] = 'bob'
        session.save()

        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 200)
        data = response.json()

        # Should return Alice's plan (Standard) because it now uses request.user
        alice_profile = UserProfile.objects.get(user=self.user1)
        self.assertEqual(data['plan'], alice_profile.plan)
