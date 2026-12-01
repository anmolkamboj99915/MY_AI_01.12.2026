from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db.utils import IntegrityError

User = get_user_model()

class UserModelTests(TestCase):
    def setUp(self):
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
        }
        self.user = User.objects.create_user(**self.user_data)

    def test_user_creation(self):
        self.assertEqual(self.user.username, self.user_data['username'])
        self.assertEqual(self.user.email, self.user_data['email'])
        self.assertTrue(self.user.check_password(self.user_data['password']))

    def test_user_email_uniqueness(self):
        with self.assertRaises(IntegrityError):
            User.objects.create_user(
                username='testuser2',
                email=self.user_data['email'],
                password='testpass123'
            )

    def test_user_username_uniqueness(self):
        with self.assertRaises(IntegrityError):
            User.objects.create_user(
                username=self.user_data['username'],
                email='another@example.com',
                password='testpass123'
            )

    def test_user_email_validation(self):
        invalid_emails = [
            'plainaddress',
            '@missingusername.com',
            'username@.com',
            'username@domain..com',
        ]

        for email in invalid_emails:
            with self.subTest(email=email):
                with self.assertRaises(ValidationError):
                    user = User(username=f'testuser_{email}', email=email)
                    user.full_clean()

    def test_user_required_fields(self):
        required_fields = ['username', 'email', 'password']

        for field in required_fields:
            with self.subTest(field=field):
                with self.assertRaises(TypeError):
                    User.objects.create_user(**{k: v for k, v in self.user_data.items() if k != field})

    def test_user_str_method(self):
        self.assertEqual(str(self.user), self.user.username)

    def test_user_get_full_name(self):
        self.assertEqual(self.user.get_full_name(), '')

    def test_user_get_short_name(self):
        self.assertEqual(self.user.get_short_name(), self.user.username)

    def test_user_is_active_default(self):
        self.assertTrue(self.user.is_active)

    def test_user_is_staff_default(self):
        self.assertFalse(self.user.is_staff)

    def test_user_is_superuser_default(self):
        self.assertFalse(self.user.is_superuser)

    def test_user_has_usable_password(self):
        self.assertTrue(self.user.has_usable_password())

    def test_user_set_password(self):
        new_password = 'newpassword123'
        self.user.set_password(new_password)
        self.user.save()
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_password))