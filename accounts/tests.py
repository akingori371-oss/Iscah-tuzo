from django.test import TestCase
from rest_framework.test import APITestCase
from django.urls import reverse
from .models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model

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


class LoginTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
           username="logintest",
           email="login@example.com",
           password="StrongPass123",
        )

    def test_successful_login(self):
        data = {
    "email": "login@example.com",
    "password": "StrongPassword123!"
}
        respone = self.client.post(
            reverse("login"),
            data
        )

        self.assertEqual(respone.status_code,200)

        self.assertIn("access", respone.data)
        self.assertIn("refresh", respone.data)

    def test_invalid_email(self):
     data = {
        "email": "wrong@example.com",
        "password": "StrongPassword123!"
    }

     response = self.client.post(
        reverse("login"),
        data
    )

     self.assertEqual(response.status_code, 400)  

    def test_invalid_password(self):
     data = {
        "email": "login@example.com",
        "password": "WrongPassword123!"
    }

     response = self.client.post(
        reverse("login"),
        data
    )

     self.assertEqual(response.status_code, 400)   

    def test_invalid_email_and_password(self):
     data = {
        "email": "wrong@example.com",
        "password": "WrongPassword123!"
    }

     response = self.client.post(
        reverse("login"),
        data
    )

     self.assertEqual(response.status_code, 400) 


class RefreshToken(APITestCase):
    def setUp(self):  
        self.user = User.objects.create_user(
            username="refreshtest",
            email="refresh@example.com",
            password="StrongPassword123",
         ) 

        self.refresh = RefreshToken.for_user(self.user)

    def test_successful_token_refresh(self):
       data = {
           "refresh" : str(self.refresh)
       } 

       response = self.client.post(
          reverse("token_refresh"),
          data
       )   
       self.assertEqual(response.status_code,200)
       self.assertIn("access",response.data)

    def test_invalid_refresh_token(self):
     data = {
        "refresh": "this-is-not-a-valid-token"
    }

     response = self.client.post(
        reverse("token_refresh"),
        data
    )

     self.assertEqual(response.status_code, 401)


class TokenRefreshTests(APITestCase):
         def setUp(self):
            user = get_user_model()

            self.user = User.objects.create_user(
               username="refreshuser",
               email="refresh@example.com",
               password="TestPasseord123",
            )

            self.refresh = RefreshToken.for_user(self.user)







