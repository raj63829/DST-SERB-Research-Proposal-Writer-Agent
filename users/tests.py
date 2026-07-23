from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class UserAuthenticationTestCase(TestCase):
    def setUp(self):
        self.username = 'testresearcher'
        self.password = 'SecurePass123!'
        self.user = User.objects.create_user(
            username=self.username,
            email='researcher@university.edu',
            password=self.password
        )

    def test_login_view(self):
        response = self.client.post(reverse('users:login'), {
            'username': self.username,
            'password': self.password,
        })
        self.assertEqual(response.status_code, 302)

    def test_registration_view(self):
        response = self.client.post(reverse('users:register'), {
            'username': 'newuser',
            'email': 'new@university.edu',
            'password1': 'NewPassWord123!',
            'password2': 'NewPassWord123!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_profile_view_requires_login(self):
        response = self.client.get(reverse('users:profile'))
        self.assertNotEqual(response.status_code, 200)
        self.client.login(username=self.username, password=self.password)
        response = self.client.get(reverse('users:profile'))
        self.assertEqual(response.status_code, 200)

