from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json
from unittest.mock import patch, MagicMock

class IDORTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user_a = User.objects.create_user(username='user_a', password='password')
        self.user_b = User.objects.create_user(username='user_b', password='password')
        UserProfile.objects.create(user=self.user_a, plan=UserProfile.PLAN_STANDARD)
        UserProfile.objects.create(user=self.user_b, plan=UserProfile.PLAN_STANDARD)

    def test_payment_submit_dummy_auth_required(self):
        # Unauthenticated request should fail
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps({
                                        'plan': UserProfile.PLAN_ENTERPRISE,
                                        'username': 'user_b'
                                    }),
                                    content_type='application/json')

        self.assertEqual(response.status_code, 401)

    def test_payment_submit_dummy_fixed(self):
        self.client.force_login(self.user_a)
        # Attempt to change user_b's plan while logged in as user_a
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps({
                                        'plan': UserProfile.PLAN_ENTERPRISE,
                                        'username': 'user_b'
                                    }),
                                    content_type='application/json')

        self.assertEqual(response.status_code, 200)

        # user_a's plan should be changed, NOT user_b's
        user_a_profile = UserProfile.objects.get(user=self.user_a)
        user_b_profile = UserProfile.objects.get(user=self.user_b)
        self.assertEqual(user_a_profile.plan, UserProfile.PLAN_ENTERPRISE)
        self.assertEqual(user_b_profile.plan, UserProfile.PLAN_STANDARD)

    @patch('stripe.PaymentIntent.retrieve')
    def test_confirm_payment_fixed(self, mock_retrieve):
        # Mock successful payment
        mock_pi = MagicMock()
        mock_pi.status = 'succeeded'
        mock_retrieve.return_value = mock_pi

        self.client.force_login(self.user_a)
        # Attempt to change user_b's plan while logged in as user_a
        response = self.client.post('/payment/confirm/',
                                    data=json.dumps({
                                        'payment_intent_id': 'pi_123',
                                        'plan': UserProfile.PLAN_PROFESSIONAL,
                                        'username': 'user_b'
                                    }),
                                    content_type='application/json')

        self.assertEqual(response.status_code, 200)

        # user_a's plan should be changed, NOT user_b's
        user_a_profile = UserProfile.objects.get(user=self.user_a)
        user_b_profile = UserProfile.objects.get(user=self.user_b)
        self.assertEqual(user_a_profile.plan, UserProfile.PLAN_PROFESSIONAL)
        self.assertEqual(user_b_profile.plan, UserProfile.PLAN_STANDARD)

    def test_sim_access_fixed(self):
        # Set malicious session (should be ignored now)
        session = self.client.session
        session['ukbic_user'] = 'user_b'
        session.save()

        # user_a is logged in
        self.client.force_login(self.user_a)

        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 200)
        data = response.json()

        # Should return user_a's information, not user_b's
        # Both currently have STANDARD, so let's change user_a's to be sure
        profile_a = UserProfile.objects.get(user=self.user_a)
        profile_a.plan = UserProfile.PLAN_ENTERPRISE
        profile_a.save()

        response = self.client.get('/api/sim/access/')
        data = response.json()
        self.assertEqual(data['plan'], UserProfile.PLAN_ENTERPRISE)
