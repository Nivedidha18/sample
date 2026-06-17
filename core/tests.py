from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
from django.urls import reverse
import json

class SecurityTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='user1', password='password1')
        self.user2 = User.objects.create_user(username='user2', password='password2')
        UserProfile.objects.get_or_create(user=self.user1)
        UserProfile.objects.get_or_create(user=self.user2)

    def test_sim_access_requires_login(self):
        """Verify that sim_access endpoint requires authentication."""
        response = self.client.get(reverse('sim_access'))
        # Should redirect to login or return 302
        self.assertEqual(response.status_code, 302)

    def test_confirm_payment_requires_login(self):
        """Verify that confirm_payment endpoint requires authentication."""
        response = self.client.post(reverse('confirm_payment'), data={}, content_type='application/json')
        self.assertEqual(response.status_code, 302)

    def test_payment_submit_dummy_requires_login(self):
        """Verify that payment_submit_dummy endpoint requires authentication."""
        response = self.client.post(reverse('payment_submit_dummy'), data={}, content_type='application/json')
        self.assertEqual(response.status_code, 302)

    def test_idor_prevention_dummy_payment(self):
        """Verify that a user cannot update another user's plan via dummy payment."""
        self.client.login(username='user1', password='password1')

        # Try to change user2's plan by providing user2's username in payload (which should be ignored)
        payload = {
            'plan': 'enterprise',
            'username': 'user2'
        }
        response = self.client.post(reverse('payment_submit_dummy'), data=json.dumps(payload), content_type='application/json')
        self.assertEqual(response.status_code, 200)

        # Verify user1's plan was updated
        self.user1.profile.refresh_from_db()
        self.assertEqual(self.user1.profile.plan, 'enterprise')

        # Verify user2's plan remains standard
        self.user2.profile.refresh_from_db()
        self.assertEqual(self.user2.profile.plan, 'standard')

    def test_idor_prevention_sim_access(self):
        """Verify that sim_access returns the plan of the authenticated user, regardless of session flags."""
        self.client.login(username='user1', password='password1')

        # Set a session variable that might have been used for IDOR
        session = self.client.session
        session['ukbic_user'] = 'user2'
        session.save()

        response = self.client.get(reverse('sim_access'))
        self.assertEqual(response.status_code, 200)
        data = response.json()

        # Should return user1's plan (standard), not user2's
        self.assertEqual(data['plan'], 'standard')
