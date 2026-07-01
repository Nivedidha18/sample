from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')

    def test_payment_submit_dummy_unauthenticated(self):
        """Test that unauthenticated requests are rejected."""
        response = self.client.post(
            reverse('payment_submit_dummy'),
            data=json.dumps({'plan': 'enterprise'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)

    def test_payment_submit_dummy_idor_blocked(self):
        """Test that user1 cannot upgrade user2's plan even if they try to pass a username."""
        self.client.login(username='user1', password='password123')

        # user1 tries to upgrade user2 by passing username in payload
        response = self.client.post(
            reverse('payment_submit_dummy'),
            data=json.dumps({
                'plan': 'enterprise',
                'username': 'user2'
            }),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)

        # Check user1 was upgraded, NOT user2
        user1_profile = UserProfile.objects.get(user=self.user1)
        self.assertEqual(user1_profile.plan, 'enterprise')

        user2_profile, _ = UserProfile.objects.get_or_create(user=self.user2)
        self.assertEqual(user2_profile.plan, UserProfile.PLAN_STANDARD)

    def test_sim_access_unauthenticated(self):
        """Test that sim_access returns 401 for unauthenticated users."""
        response = self.client.get(reverse('sim_access'))
        self.assertEqual(response.status_code, 401)
        data = response.json()
        self.assertFalse(data['allowed'])

    def test_create_payment_intent_unauthenticated(self):
        """Test that create_payment_intent returns 401 for unauthenticated users."""
        response = self.client.post(
            reverse('create_payment_intent'),
            data=json.dumps({'plan': 'enterprise'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)

    def test_confirm_payment_unauthenticated(self):
        """Test that confirm_payment returns 401 for unauthenticated users."""
        response = self.client.post(
            reverse('confirm_payment'),
            data=json.dumps({
                'payment_intent_id': 'pi_123',
                'plan': 'enterprise'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)
