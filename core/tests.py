from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json
from unittest.mock import patch

class SecurityTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password456')
        UserProfile.objects.get_or_create(user=self.user1)
        UserProfile.objects.get_or_create(user=self.user2)

    def test_hardcoded_login_should_fail(self):
        # admin/admin should no longer work
        response = self.client.post('/api/auth/login/',
                                    data=json.dumps({'username': 'admin', 'password': 'admin'}),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 401)
        self.assertFalse(response.json()['ok'])

    def test_idor_payment_submit_dummy_should_fail(self):
        # Login as user1
        self.client.login(username='user1', password='password123')

        # Try to update user2's plan
        payload = {
            'plan': 'enterprise',
            'username': 'user2'
        }
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps(payload),
                                    content_type='application/json')

        # Depending on implementation, it might ignore username and update current user,
        # or return error. We want to ensure user2 is NOT updated.
        user2_profile = UserProfile.objects.get(user=self.user2)
        self.assertNotEqual(user2_profile.plan, 'enterprise')

        # Current user user1 might have been updated if that's the fix
        user1_profile = UserProfile.objects.get(user=self.user1)
        self.assertEqual(user1_profile.plan, 'enterprise')

    @patch('stripe.PaymentIntent.retrieve')
    def test_idor_confirm_payment_should_fail(self, mock_retrieve):
        # Mock successful Stripe payment
        mock_retrieve.return_value.status = 'succeeded'
        mock_retrieve.return_value.id = 'pi_test_123'

        # Login as user1
        self.client.login(username='user1', password='password123')

        # Try to update user2's plan
        payload = {
            'payment_intent_id': 'pi_test_123',
            'plan': 'professional',
            'username': 'user2'
        }
        response = self.client.post('/payment/confirm/',
                                    data=json.dumps(payload),
                                    content_type='application/json')

        # user2 should not be updated
        user2_profile = UserProfile.objects.get(user=self.user2)
        self.assertNotEqual(user2_profile.plan, 'professional')

        # user1 should be updated
        user1_profile = UserProfile.objects.get(user=self.user1)
        self.assertEqual(user1_profile.plan, 'professional')

    def test_sim_access_should_respect_logged_in_user(self):
        # Login as user1
        self.client.login(username='user1', password='password123')

        # Manipulate session to claim to be user2
        session = self.client.session
        session['ukbic_user'] = 'user2'
        session.save()

        # Update user2's plan (directly in DB for setup)
        user2_profile = UserProfile.objects.get(user=self.user2)
        user2_profile.plan = 'professional'
        user2_profile.save()

        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 200)

        # It should return user1's plan, NOT user2's
        self.assertEqual(response.json()['plan'], 'standard') # user1's plan
