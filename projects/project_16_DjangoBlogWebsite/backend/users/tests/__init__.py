# backend/users/tests/__init__.py
from django.test import TestCase

class UserTests(TestCase):
    def setUp(self):
        """Set up test data"""
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123'
        }

    def test_user_creation(self):
        """Test user creation"""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        user = User.objects.create_user(
            username=self.user_data['username'],
            email=self.user_data['email'],
            password=self.user_data['password']
        )
        self.assertEqual(user.username, self.user_data['username'])
        self.assertEqual(user.email, self.user_data['email'])
        self.assertTrue(user.check_password(self.user_data['password']))

    def test_user_model_fields(self):
        """Test required fields in user model"""
        from django.contrib.auth import get_user_model
        User = get_user_model()

        # Test username is required
        with self.assertRaises(TypeError):
            User.objects.create_user(
                email=self.user_data['email'],
                password=self.user_data['password']
            )

        # Test email is required
        with self.assertRaises(TypeError):
            User.objects.create_user(
                username=self.user_data['username'],
                password=self.user_data['password']
            )

        # Test password is required
        with self.assertRaises(TypeError):
            User.objects.create_user(
                username=self.user_data['username'],
                email=self.user_data['email']
            )

    def test_user_str_representation(self):
        """Test user string representation"""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        user = User.objects.create_user(
            username=self.user_data['username'],
            email=self.user_data['email'],
            password=self.user_data['password']
        )
        self.assertEqual(str(user), self.user_data['username'])

    def test_user_email_uniqueness(self):
        """Test email uniqueness constraint"""
        from django.contrib.auth import get_user_model
        User = get_user_model()

        # Create first user
        User.objects.create_user(
            username='user1',
            email=self.user_data['email'],
            password=self.user_data['password']
        )

        # Try to create second user with same email
        with self.assertRaises(Exception):
            User.objects.create_user(
                username='user2',
                email=self.user_data['email'],
                password='anotherpass123'
            )

    def test_user_password_validation(self):
        """Test password validation"""
        from django.contrib.auth import get_user_model
        User = get_user_model()

        # Test weak password
        with self.assertRaises(ValueError):
            User.objects.create_user(
                username='weakpassuser',
                email='weak@example.com',
                password='123'
            )

        # Test valid password
        user = User.objects.create_user(
            username='strongpassuser',
            email='strong@example.com',
            password='Str0ngP@ssw0rd!'
        )
        self.assertTrue(user.check_password('Str0ngP@ssw0rd!'))