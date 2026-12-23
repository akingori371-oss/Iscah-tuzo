from django.test import TestCase
from django.test import override_settings
from rest_framework.test import APITestCase
from django.urls import reverse
from .models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from .models import PassReset
from django.core import mail
from django.contrib.auth.hashers import check_password
import re
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from datetime import timedelta
from django.core import signing
from django.contrib.auth import get_user_model
from .models import PassReset
from unittest.mock import patch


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

        response = self.client.post(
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
            "confirm_password" : "DifferentPass123",
        }

        response = self.client.post(
            reverse("register"),
            data
        )

        self.assertEqual(response.status_code,400)

        self.assertFalse(
            User.objects.filter(email="test2@example.com").exists()
        )

    def test_weak_passwords(self):
        data = {
            "username" : "testuser3",
            "email" : "test3@example.com",
            "first_name" : "Test",
            "last_name" : "User",
            "password" : "123",
            "confirm_password" : "123",
        }  

        response = self.client.post(
            reverse("register"),
            data
        )  

        self.assertEqual(response.status_code,400)

        self.assertFalse(
            User.objects.filter(email = "test3@example.com").exists()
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
    "password": "StrongPass123"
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



class RefreshTokenTests(APITestCase):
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

    def test_missing_refresh_token(self):
       data = {}

       response = self.client.post(
          reverse("token_refresh"),
          data          
       )

       self.assertEqual(response.status_code,400)

class UserDetailTests(APITestCase):
   def setUp(self):
      self.user = User.objects.create_user(
         username="detailuser",
         email="detail@example.com",
         password="StronPass.com",
      )

   def test_unautharized_user(self):
      respone = self.client.post(
         reverse("user_detail")
      )         

      self.assertEqual(respone.status_code,401)
      
   def test_authenticated_user(self):
      refresh = RefreshToken.for_user(self.user)
      access = refresh.access_token

      self.client.credentials(
         HTTP_AUTHORIZATION=f"Bearer {access}"
      )  
      response = self.client.get(
         reverse("user_detail")
      )

      self.assertEqual(response.status_code,200)
      self.assertEqual(response.data["email"],"detail@example.com")
   def test_invalid_access_token(self):
      self.client.credentials(HTTP_AUTHORIZATION="Bearer invalid-token")
      response = self.client.get(reverse("user_detail"))
      self.assertEqual(response.status_code, 401)

   def test_user_details_returned_correctly(self):
      refresh = RefreshToken.for_user(self.user)
      self.client.credentials(
         HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
      )
      response = self.client.get(reverse("user_detail"))
      self.assertEqual(response.data["username"], "detailuser")
      self.assertEqual(response.data["first_name"], "")
      self.assertEqual(response.data["last_name"], "")

class LogoutTests(APITestCase):
   def setUp(self):
      self.user = User.objects.create_user(
         username="logoutuser",
         email="logout@example.com",
         password="StrongPass123",
      )

      self.refresh = RefreshToken.for_user(self.user)

   def test_successful_logout(self):
      data = {"refresh": str(self.refresh)}

      response = self.client.post(
         reverse("logout") ,
         data)

      self.assertEqual(response.status_code,200)


   def test_blacklisted_refresh_token(self):
      self.client.post(
         reverse("logout"),
         {"refresh" : str(self.refresh)}
      )  
      response = self.client.post(
         reverse("token_refresh"),
         {"refresh" : str(self.refresh)}
      )

      self.assertEqual(response.status_code,401)


   def test_invalid_refresh_token(self):
    data = {"refresh": "invalid-token"}

    response = self.client.post(
        reverse("logout"),
        data
    )

    self.assertEqual(response.status_code, 401)  

   def test_missing_refresh_token(self):
    data = {}

    response = self.client.post(
        reverse("logout"),
        data
    )

    self.assertEqual(response.status_code, 400) 


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class PassResetTests(APITestCase):
   def setUp(self):
      self.user = User.objects.create_user(
         username="resetuser",
         email="reset@example.com",
         password="StrongPass123",
      )

   def test_successful_pass_reset(self):
      data ={
         "email" : "reset@example.com"
      }   

      response = self.client.post(
         reverse("password_reset"),
         data
      )

      self.assertEqual(response.status_code,200)

   def test_pass_reset_created(self):
      data = {
         "email" : "reset@example.com",
      }  

      res = self.client.post(
         reverse("password_reset"),
         data
      )

      self.assertEqual(res.status_code,200)

      self.assertEqual(
         res.data["detail"],
         "if the account exists,an OTP will be sent"
      )

      self.assertTrue(
         PassReset.objects.filter(user = self.user).exists()
      )

   def _request_reset_and_get_otp(self):
      response = self.client.post(
         reverse("password_reset"),
         {"email": "reset@example.com"}
      )
      self.assertEqual(response.status_code, 200)
      match = re.search(r"\b(\d{6})\b", mail.outbox[-1].body)
      self.assertIsNotNone(match, "Reset email should contain a six-digit OTP")
      return match.group(1)

   def test_otp_is_hashed(self):
      otp = self._request_reset_and_get_otp()
      reset = PassReset.objects.get(user=self.user)
      self.assertTrue(check_password(otp, reset.otp))

   def test_pass_reset_invalid_email(self):
      response = self.client.post(
         reverse("password_reset"),
         {"email": "unknown@example.com"}
      )
      self.assertEqual(response.status_code, 200)
      self.assertFalse(PassReset.objects.exists())
      self.assertEqual(len(mail.outbox), 0)

   def test_pass_reset_email_sent(self):
      response = self.client.post(
         reverse("password_reset"),
         {"email": "reset@example.com"}
      )
      self.assertEqual(response.status_code, 200)
      self.assertEqual(len(mail.outbox), 1)
      self.assertEqual(mail.outbox[0].to, ["reset@example.com"])

   def test_otp_is_six_digits(self):
      otp = self._request_reset_and_get_otp()
      self.assertEqual(len(otp), 6)
      self.assertTrue(otp.isdigit())

   def test_previous_otp_invalidated(self):
      self._request_reset_and_get_otp()
      first_reset = PassReset.objects.get(user=self.user)
      self._request_reset_and_get_otp()
      first_reset.refresh_from_db()
      self.assertTrue(first_reset.is_used)
      self.assertEqual(
         PassReset.objects.filter(user=self.user, is_used=False).count(), 1
      )


class VerifyOtpTeests(APITestCase):
   def setUp(self):
    self.user = User.objects.create_user(
       username="testuser",
       email="test@example.com",
       password="StrongPass123",
    )    

    self.otp = "123456"

    self.reset = PassReset.objects.create(
      user = self.user,
      otp=make_password(self.otp)
    )

   def test_verify_otp_success(self):
      response = self.client.post(
         reverse("verify_otp"),
         {
            "email" : "test@example.com",
            "otp" : self.otp
         }
         )

      self.assertEqual(response.status_code,200)
      self.assertTrue(response.data["reset_token"])

   def test_incorrect_otp(self):
      response = self.client.post(
         reverse("verify_otp"),
         {
            "email" : "test@example.com",
            "otp" : "678901"
         })

      self.assertEqual(response.status_code,400)
      self.reset.refresh_from_db()
      self.assertEqual(self.reset.attempts, 1)

   def test_expired_otp(self):
      self.reset.created_at = timezone.now() - timedelta(minutes=11)
      self.reset.save(update_fields=["created_at"])
      res = self.client.post(
         reverse("verify_otp"),
         {
            "email" : "test@example.com",
            "otp" : self.otp
         })
      self.assertEqual(res.status_code,400)
      self.reset.refresh_from_db()
      self.assertTrue(self.reset.is_used)

   def test_used_otp(self):
      self.reset.is_used = True
      self.reset.save(update_fields=["is_used"])
      
      res = self.client.post(
         reverse("verify_otp"),
         {
            "email" : "test@example.com",
            "otp" : self.otp
         })
      self.assertEqual(res.status_code,400)
      self.assertTrue(self.reset.is_used)

   def test_non_existant_user(self):
      res = self.client.post(
         reverse("verify_otp"),
         {
            "email" : "unknown@example.com",
            "otp" : self.otp
         })

      self.assertEqual(res.status_code,400)  

   def test_missing_email(self):
    res = self.client.post(
        reverse("verify_otp"),
        {
            "email": "test@example.com"
        }
    )

    self.assertEqual(res.status_code, 400)

   def test_missing_otp(self):
    res = self.client.post(
        reverse("verify_otp"),
        {
            "otp": self.otp
        }
    )

    self.assertEqual(res.status_code, 400) 


class SetNewPassView(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="forgotPass"
        )

        self.reset = PassReset.objects.create(
            user=self.user,
            otp=make_password("123456")
        )

        self.reset_token = signing.dumps({
            "user_id": self.user.id,
            "reset_id": self.reset.id
        })

    def test_successful_password_reset(self):
      response = self.client.post(
    reverse("set_new_password"),
    {
        "reset_token": self.reset_token,
        "password": "NewStrongPass123!",
        "confirm_password": "NewStrongPass123!"
    }
)
      self.assertEqual(response.status_code,200)
      self.user.refresh_from_db()
      self.assertTrue(self.user.check_password("NewStrongPass123!"))
      self.reset.refresh_from_db()
      self.assertTrue(self.reset.is_used)

    def test_invalid_reset_token(self):
        res = self.client.post(
           reverse("set_new_password"),
           {
              "reset_token" : "Invalid token",
              "password" : "NewPass124",
              "confirm_password" : "NewPass124"
           }
)
        self.assertEqual(res.status_code,400)

    @patch("accounts.views.signing.loads")
    def test_expired_reset_token(self, mock_loads):
        mock_loads.side_effect = signing.SignatureExpired
        response = self.client.post(
            reverse("set_new_password"),
            {
                "reset_token": self.reset_token,
                "password": "NewStrongPass123!",
                "confirm_password": "NewStrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 400)

    def test_weak_password(self):
        response = self.client.post(
            reverse("set_new_password"),
            {
                "reset_token": self.reset_token,
                "password": "123",
                "confirm_password": "123",
            },
        )
        self.assertEqual(response.status_code, 400)

    def test_password_mismatch(self):
        response = self.client.post(
            reverse("set_new_password"),
            {
                "reset_token": self.reset_token,
                "password": "NewStrongPass123!",
                "confirm_password": "OtherStrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 400)

    def test_missing_password(self):
        response = self.client.post(
            reverse("set_new_password"),
            {
                "reset_token": self.reset_token,
                "confirm_password": "NewStrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 400)

    def test_missing_confirm_password(self):
        response = self.client.post(
            reverse("set_new_password"),
            {
                "reset_token": self.reset_token,
                "password": "NewStrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 400)

    def test_reused_reset_token(self):
        self.reset.is_used = True
        self.reset.save(update_fields=["is_used"])
        response = self.client.post(
            reverse("set_new_password"),
            {
                "reset_token": self.reset_token,
                "password": "NewStrongPass123!",
                "confirm_password": "NewStrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 400)


class RoleChangeTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="StrongPass123",
            role="owner",
        )
        self.manager = User.objects.create_user(
            username="manager",
            email="manager@example.com",
            password="StrongPass123",
            role="manager",
        )
        self.customer = User.objects.create_user(
            username="customer",
            email="customer@example.com",
            password="StrongPass123",
            role="customer",
        )

    def auth_as(self, user):
        access = RefreshToken.for_user(user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

    def test_owner_promotes_customer(self):
        self.auth_as(self.owner)
        response = self.client.post(
            reverse("manager_appointment"),
            {"user_id": self.customer.id},
        )
        self.assertEqual(response.status_code, 200)
        self.customer.refresh_from_db()
        self.assertEqual(self.customer.role, "manager")

    def test_owner_demotes_manager(self):
        self.auth_as(self.owner)
        response = self.client.post(
            reverse("manager_demotion"),
            {"user_id": self.manager.id},
        )
        self.assertEqual(response.status_code, 200)
        self.manager.refresh_from_db()
        self.assertEqual(self.manager.role, "customer")

    def test_customer_cannot_promote(self):
        self.auth_as(self.customer)
        response = self.client.post(
            reverse("manager_appointment"),
            {"user_id": self.customer.id},
        )
        self.assertEqual(response.status_code, 403)
        self.customer.refresh_from_db()
        self.assertEqual(self.customer.role, "customer")

    def test_manager_cannot_demote(self):
        self.auth_as(self.manager)
        response = self.client.post(
            reverse("manager_demotion"),
            {"user_id": self.manager.id},
        )
        self.assertEqual(response.status_code, 403)
        self.manager.refresh_from_db()
        self.assertEqual(self.manager.role, "manager")

    def test_nonexistent_user_id(self):
        self.auth_as(self.owner)
        response = self.client.post(
            reverse("manager_appointment"),
            {"user_id": 999999},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("User not found.", str(response.data))

    def test_cannot_promote_existing_manager(self):
        self.auth_as(self.owner)
        response = self.client.post(
            reverse("manager_appointment"),
            {"user_id": self.manager.id},
        )
        self.assertEqual(response.status_code, 400)
        self.manager.refresh_from_db()
        self.assertEqual(self.manager.role, "manager") 
