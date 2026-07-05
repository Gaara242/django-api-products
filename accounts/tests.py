from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import User


class AuthTests(APITestCase):
    def setUp(self):
        self.register_url = reverse("register")
        self.token_url = reverse("token_obtain_pair")
        self.profile_url = reverse("profile")

    def test_login_with_email_and_password(self):
        User.objects.create_user(
            username="alice",
            email="alice@example.com",
            password="StrongPass123",
        )

        response = self.client.post(
            self.token_url,
            {"email": "alice@example.com", "password": "StrongPass123"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_profile_retrieve_update_and_delete(self):
        user = User.objects.create_user(
            username="bob",
            email="bob@example.com",
            password="StrongPass123",
        )
        self.client.force_authenticate(user=user)

        retrieve_response = self.client.get(self.profile_url)
        self.assertEqual(retrieve_response.status_code, status.HTTP_200_OK)
        self.assertEqual(retrieve_response.data["email"], "bob@example.com")

        update_response = self.client.patch(
            self.profile_url,
            {"first_name": "Bob", "last_name": "Martin"},
            format="json",
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(update_response.data["first_name"], "Bob")

        delete_response = self.client.delete(self.profile_url)
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(pk=user.pk).exists())
