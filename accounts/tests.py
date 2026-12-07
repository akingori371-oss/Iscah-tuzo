from django.test import TestCase
from rest_framework.test import APITestCase
from django.urls import reverse
from .models import User

class RegistrationClass(APITestCase):
    def test_successful_registration(self):
        data = {
            "username" : "testuser",
            "email" : "test@example.com",
            "first_name" : "Test",
            "last_name" : "User",
            "password" : "StrongPass123",
            "confirm_password" : "StrongPass123",
        }

        response = self.client.data(
            reverse("register"),
            data
        )

        self.assertEqual(response.status_code,201)

        self.assertTrue(
            User.objects.filter(email="test@example.com").exists()
        )

    def test_password_missmatch(self):
        data = {
            "username" : "testuser2",
            "email" : "test2@example.com",
            "first_name" : "Test",
            "last_name" : "User",
            "password" : "StrongPass123",
            "password" : "DifferentPass123",
        }

        response = self.client.post(
            reverse("register"),
            data
        )

        self.assertEqual(response.status_code,400)

        self.assertFalse(
            User.objects.filter(email="test2@gmail.com").exists()
        )

    def test_weak_passwords(self):
        data = {
            "username" : "testuser3",
            "email" : "test3@example.com",
            "first_name" : "Test",
            "last_name" : "User",
            "password" : "123",
            "password" : "123",
        }  

        response = self.client.post(
            reverse("register"),
            data
        )  

        self.assertEqual(response.status_code,400)

        self.assertFalse(
            User.objects.filter(email = "test3@gmail.com").exists()
        )






