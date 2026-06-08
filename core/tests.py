from django.test import TestCase, Client
from django.contrib.auth.models import User
import json

class SecurityTestCase(TestCase):
    def setUp(self):
        self.client = Client()

    def test_hardcoded_credentials_removed(self):
        """Test that hardcoded credentials NO LONGER log in (Fix for CRITICAL vulnerability)."""
        # Ensure 'admin' user doesn't exist or has a different password
        User.objects.filter(username='admin').delete()

        response = self.client.post(
            '/api/auth/login/',
            data=json.dumps({'username': 'admin', 'password': 'admin'}),
            content_type='application/json'
        )
        # Should now return 401 because 'admin' is no longer hardcoded
        self.assertEqual(response.status_code, 401)
        self.assertFalse(response.json()['ok'])

    def test_legitimate_login_works(self):
        """Test that normal Django authentication still works."""
        User.objects.create_user(username='realuser', password='securepassword123')

        response = self.client.post(
            '/api/auth/login/',
            data=json.dumps({'username': 'realuser', 'password': 'securepassword123'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['ok'])
