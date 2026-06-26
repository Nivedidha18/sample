from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json
from unittest.mock import patch, MagicMock

class SecurityIDORTest(TestCase):
    def setUp(self):
        self.user_alice = User.objects.create_user(username='alice', password='password123')
        self.user_bob = User.objects.create_user(username='bob', password='password123')
        # Create initial profiles
        UserProfile.objects.create(user=self.user_alice, plan=UserProfile.PLAN_STANDARD)
        UserProfile.objects.create(user=self.user_bob, plan=UserProfile.PLAN_STANDARD)
        self.client = Client()

    def test_payment_submit_dummy_idor(self):
        # Alice is logged in
        self.client.login(username='alice', password='password123')

        # Alice tries to upgrade Bob's plan via IDOR
        response = self.client.post('/payment/submit-dummy/',
            data=json.dumps({'plan': 'enterprise', 'username': 'bob'}),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)

        # Check Bob's profile
        bob_profile = UserProfile.objects.get(user=self.user_bob)
        # It should still be standard
        self.assertEqual(bob_profile.plan, UserProfile.PLAN_STANDARD, "Vulnerability: Alice could change Bob's plan!")

        # Check Alice's profile - it should be the one upgraded
        alice_profile = UserProfile.objects.get(user=self.user_alice)
        self.assertEqual(alice_profile.plan, 'enterprise')

    def test_sim_access_idor(self):
        # Alice is logged in
        self.client.login(username='alice', password='password123')

        # Manually set Bob's plan to professional
        bob_profile = UserProfile.objects.get(user=self.user_bob)
        bob_profile.plan = UserProfile.PLAN_PROFESSIONAL
        bob_profile.save()

        # Alice tries to see Bob's access by manipulating session
        session = self.client.session
        session['ukbic_user'] = 'bob'
        session.save()

        response = self.client.get('/api/sim/access/')
        data = response.json()

        # It should return Alice's plan (standard), not Bob's (professional)
        self.assertEqual(data['plan'], UserProfile.PLAN_STANDARD, "Vulnerability: Alice could see Bob's plan!")

    @patch('stripe.PaymentIntent.retrieve')
    def test_confirm_payment_idor(self, mock_retrieve):
        # Alice is logged in
        self.client.login(username='alice', password='password123')

        # Mock successful payment
        mock_intent = MagicMock()
        mock_intent.status = 'succeeded'
        mock_intent.id = 'pi_123'
        mock_retrieve.return_value = mock_intent

        # Alice tries to confirm payment for Bob
        response = self.client.post('/payment/confirm/',
            data=json.dumps({
                'payment_intent_id': 'pi_123',
                'plan': 'enterprise',
                'username': 'bob'
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)

        # Check Bob's profile
        bob_profile = UserProfile.objects.get(user=self.user_bob)
        self.assertEqual(bob_profile.plan, UserProfile.PLAN_STANDARD, "Vulnerability: Alice could change Bob's plan via confirm_payment!")

        # Check Alice's profile
        alice_profile = UserProfile.objects.get(user=self.user_alice)
        self.assertEqual(alice_profile.plan, 'enterprise')
