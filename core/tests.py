from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')
        UserProfile.objects.get_or_create(user=self.user1, plan='standard')
        UserProfile.objects.get_or_create(user=self.user2, plan='standard')

    def test_idor_payment_submit_dummy(self):
        # User 1 is logged in
        self.client.login(username='user1', password='password123')

        # User 1 tries to update User 2's plan by providing user2's username in payload
        # The view should now ignore 'username' in payload and use request.user (user1)
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps({'plan': 'enterprise', 'username': 'user2'}),
                                    content_type='application/json')

        self.assertEqual(response.status_code, 200)

        # Check if user2's plan was NOT updated
        user2_profile = UserProfile.objects.get(user=self.user2)
        self.assertEqual(user2_profile.plan, 'standard')

        # Check if user1's plan WAS updated (since it's user1's session)
        user1_profile = UserProfile.objects.get(user=self.user1)
        self.assertEqual(user1_profile.plan, 'enterprise')

    def test_unauthenticated_access(self):
        # No user logged in
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps({'plan': 'enterprise'}),
                                    content_type='application/json')

        # Should redirect to login or return 302 because of @login_required
        self.assertEqual(response.status_code, 302)
