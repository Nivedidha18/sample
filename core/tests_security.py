from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityIDORTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')

    def test_payment_submit_dummy_unauthenticated(self):
        # Unauthenticated request should fail with 401
        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps({
                'username': 'user2',
                'plan': 'enterprise'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)

        # Check if user2's plan was NOT updated
        user2_profile, _ = UserProfile.objects.get_or_create(user=self.user2)
        self.assertEqual(user2_profile.plan, UserProfile.PLAN_STANDARD)

    def test_payment_submit_dummy_authenticated_isolation(self):
        # Authenticated as user1, try to change user2's plan by passing username
        # The fix should ignore the 'username' in payload and only update user1's plan
        self.client.login(username='user1', password='password123')

        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps({
                'username': 'user2',
                'plan': 'enterprise'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)

        # user1's plan should be updated
        user1_profile = UserProfile.objects.get(user=self.user1)
        self.assertEqual(user1_profile.plan, 'enterprise')

        # user2's plan should NOT be updated
        user2_profile, _ = UserProfile.objects.get_or_create(user=self.user2)
        self.assertEqual(user2_profile.plan, UserProfile.PLAN_STANDARD)

    def test_sim_access_unauthenticated(self):
        # Unauthenticated request should fail with 401
        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 401)

    def test_sim_access_authenticated_isolation(self):
        # Authenticated as user1
        self.client.login(username='user1', password='password123')

        # Try to spoof user2 via session (this shouldn't work anymore as we use request.user)
        session = self.client.session
        session['ukbic_user'] = 'user2'
        session.save()

        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)

        # It should return user1's data (standard plan), not user2's
        self.assertEqual(data['plan'], UserProfile.PLAN_STANDARD)

        # Now change user1's plan and verify
        profile = UserProfile.objects.get(user=self.user1)
        profile.plan = UserProfile.PLAN_PROFESSIONAL
        profile.save()

        response = self.client.get('/api/sim/access/')
        data = json.loads(response.content)
        self.assertEqual(data['plan'], UserProfile.PLAN_PROFESSIONAL)
