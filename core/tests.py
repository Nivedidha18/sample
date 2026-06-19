import json
from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile

class SecurityIDORTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='alice', password='password123')
        self.user2 = User.objects.create_user(username='bob', password='password123')
        UserProfile.objects.get_or_create(user=self.user1)
        UserProfile.objects.get_or_create(user=self.user2)

    def test_payment_submit_dummy_idor_protection(self):
        """
        Test that a logged-in user CANNOT update another user's plan via 'username' in payload.
        """
        # Log in as Alice
        self.client.login(username='alice', password='password123')

        # Attempt to update Bob's plan to professional
        payload = {
            'plan': 'professional',
            'username': 'bob'
        }

        response = self.client.post(
            '/payment/submit-dummy/',
            data=json.dumps(payload),
            content_type='application/json'
        )

        # Bob's profile should still be 'standard'
        bob_profile = UserProfile.objects.get(user=self.user2)
        self.assertEqual(bob_profile.plan, 'standard', "Security Breach: Alice updated Bob's plan!")

        # Alice's profile should have been updated instead (or request rejected if we enforce consistency)
        # If we ignore 'username' and use request.user, alice's plan should be professional.
        alice_profile = UserProfile.objects.get(user=self.user1)
        self.assertEqual(alice_profile.plan, 'professional')

    def test_sim_access_idor_protection(self):
        """
        Verify that sim_access strictly uses request.user and ignores session 'ukbic_user' mismatches.
        """
        self.client.login(username='alice', password='password123')

        # Set session to bob
        session = self.client.session
        session['ukbic_user'] = 'bob'
        session.save()

        # Change bob's plan to enterprise
        bob_profile = UserProfile.objects.get(user=self.user2)
        bob_profile.plan = 'enterprise'
        bob_profile.save()

        # Alice's plan is standard

        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 200)
        data = response.json()

        # Should return Alice's plan (standard), NOT Bob's (enterprise)
        self.assertEqual(data['plan'], 'standard', "Security Breach: Alice can see Bob's plan via session manipulation!")
