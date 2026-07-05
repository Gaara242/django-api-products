from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from .models import Product


class ProductTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="seller",
            email="seller@example.com",
            password="StrongPass123",
        )
        self.other_user = User.objects.create_user(
            username="buyer",
            email="buyer@example.com",
            password="StrongPass123",
        )
        self.list_url = reverse("product-list-create")

    def test_authenticated_user_can_create_product(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.list_url,
            {
                "name": "Laptop",
                "description": "Portable workstation",
                "price": "1299.99",
                "quantity": 10,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 1)
        self.assertEqual(Product.objects.first().owner, self.user)

    def test_unauthenticated_user_cannot_create_product(self):
        response = self.client.post(
            self.list_url,
            {"name": "Laptop", "price": "100.00", "quantity": 1},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_only_owner_can_update_or_delete_product(self):
        product = Product.objects.create(
            name="Phone",
            description="Smartphone",
            price="599.00",
            quantity=5,
            owner=self.user,
        )

        self.client.force_authenticate(user=self.other_user)
        update_response = self.client.patch(
            reverse("product-detail", args=[product.pk]),
            {"price": "650.00"},
            format="json",
        )
        self.assertEqual(update_response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.user)
        delete_response = self.client.delete(reverse("product-detail", args=[product.pk]))
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Product.objects.filter(pk=product.pk).exists())

