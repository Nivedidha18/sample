from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import UserProfile
import json

class SecurityIDORTest(TestCase):
    def setUp(self):
        self.victim = User.objects.create_user(username='victim', password='password123')
        self.attacker = User.objects.create_user(username='attacker', password='password123')
        UserProfile.objects.create(user=self.victim, plan=UserProfile.PLAN_STANDARD)
        UserProfile.objects.create(user=self.attacker, plan=UserProfile.PLAN_STANDARD)

    def test_payment_submit_dummy_no_idor(self):
        """Test that a logged-in attacker CANNOT upgrade another user's plan."""
        self.client.login(username='attacker', password='password123')

        # Attacker tries to upgrade victim's plan by providing victim's username
        payload = {
            "plan": "enterprise",
            "username": "victim"
        }
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps(payload),
                                    content_type='application/json')

        self.assertEqual(response.status_code, 200)

        # Check if victim's plan was updated (it SHOULD NOT BE)
        self.victim.profile.refresh_from_db()
        self.assertEqual(self.victim.profile.plan, UserProfile.PLAN_STANDARD)

        # Check if attacker's plan was updated instead (since they are the logged in user)
        self.attacker.profile.refresh_from_db()
        self.assertEqual(self.attacker.profile.plan, UserProfile.PLAN_ENTERPRISE)

    def test_payment_submit_dummy_anonymous_rejected(self):
        """Test that an anonymous user is rejected from upgrading plans."""
        payload = {
            "plan": "professional",
            "username": "victim"
        }
        response = self.client.post('/payment/submit-dummy/',
                                    data=json.dumps(payload),
                                    content_type='application/json')

        self.assertEqual(response.status_code, 401)

        # Victim's plan should remain standard
        self.victim.profile.refresh_from_db()
        self.assertEqual(self.victim.profile.plan, UserProfile.PLAN_STANDARD)

    def test_sim_access_no_idor(self):
        """Test that a user cannot check another user's access level via session manipulation."""
        self.client.login(username='attacker', password='password123')

        # Set victim's plan to enterprise
        self.victim.profile.plan = UserProfile.PLAN_ENTERPRISE
        self.victim.profile.save()

        # Attacker tries to see victim's plan by setting 'ukbic_user' in session
        session = self.client.session
        session['ukbic_user'] = 'victim'
        session.save()

        response = self.client.get('/api/sim/access/')
        self.assertEqual(response.status_code, 200)
        data = response.json()

        # It should return the attacker's plan (standard), NOT the victim's (enterprise)
        self.assertEqual(data['plan'], UserProfile.PLAN_STANDARD)
