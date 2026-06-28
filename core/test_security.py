from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityTestCase(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')
        self.client1 = Client()
        self.client2 = Client()

    def test_sim_access_unauthenticated(self):
        """Test that unauthenticated users are denied access."""
        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 401)
        data = response.json()
        self.assertFalse(data['allowed'])

    def test_payment_submit_dummy_unauthenticated(self):
        """Test that unauthenticated users cannot submit payments."""
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps({'plan': 'professional'}),
                                    content_type='application/json')
        self.assertEqual(response.status_code, 401)

    def test_idor_payment_submit_dummy(self):
        """Test that a user cannot update another user's plan via IDOR."""
        # Login user1
        self.client1.login(username='user1', password='password123')

        # Ensure profiles exist
        UserProfile.objects.get_or_create(user=self.user1)
        UserProfile.objects.get_or_create(user=self.user2)

        # Attempt to update user2's plan by providing user2's username in the payload
        # (The old code would have updated user2 if it used the payload username)
        response = self.client1.post('/payment/submit-dummy/',
                                     data=json.dumps({'plan': 'professional', 'username': 'user2'}),
                                     content_type='application/json')

        self.assertEqual(response.status_code, 200)

        # Verify user1's plan was updated, NOT user2's
        user1_profile = UserProfile.objects.get(user=self.user1)
        user2_profile = UserProfile.objects.get(user=self.user2)

        self.assertEqual(user1_profile.plan, 'professional')
        self.assertEqual(user2_profile.plan, 'standard') # user2 should remain at standard

    def test_sim_access_authenticated(self):
        """Test that authenticated users get their own access info."""
        self.client1.login(username='user1', password='password123')

        # Set user1's plan to enterprise
        profile, _ = UserProfile.objects.get_or_create(user=self.user1)
        profile.plan = 'enterprise'
        profile.save()

        response = self.client1.get('/api/sim/access/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['plan'], 'enterprise')
