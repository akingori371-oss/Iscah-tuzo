from django.shortcuts import render
from rest_framework import generics
from rest_framework.permissions import AllowAny
from .serializers import RegisterSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import LoginSerializer
from rest_framework.permissions import IsAuthenticated

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
import secrets

from .models import PassReset
from .serializers import (
    PassResetSerializer,
    VerifyOTPSerializer,
    SetNewPassSerializer
)
from django.core import signing


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self,request):
     serializer = LoginSerializer(data=request.data)
     serializer.is_valid(raise_exception=True)
     user = serializer.validated_data["user"]
     refresh = RefreshToken.for_user(user)
     access = refresh.access_token
     return Response({
        "refresh" : str(refresh),
        "access" : str(access),
        "user" : {
           "id" : user.id,
           "username" : user.username,
           "email" : user.email,
        }
     },status=status.HTTP_200_OK)


class UserDetailView(APIView):
   permission_classes = [IsAuthenticated] 

   def get(self ,request):
      user = request.user

      return Response({
         "id" : user.id,
         "username" : user.username,
         "email" : user.email,
         "first_name" : user.first_name,
         "last_name" : user.last_name,
 
      },status=status.HTTP_200_OK)

class RequestPassResestView(APIView):
   permission_classes= [AllowAny]

   def post(self , request):
      serializer = PassResetSerializer(data=request.data)
      serializer.is_valid(raise_exception=True)

      email = serializer.validated_data["email"]

      User = get_user_model()
      user = User.objects.filter(email=email).first()

      if not user:
         return Response(
            {"detail" : "if the account exists ,an OTP will be sent."},
            status = status.HTTP_200_OK
         )
      otp = str(secrets.randbelow(900000) + 100000)
      hashed_otp = make_password(otp)

      PassReset.objects.create(
         user = user,
         otp=hashed_otp
      )
      send_mail(
         "Password Reset OTP",
         f"Your Password reset code is {otp}.It expires in 10 minutes",
      )

      return Response(
         {"detail" : "if the account exists,an OTP will be sent"},
         status = status.HTTP_200_OK
      )


class VerifyOTPView(APIView):
   permission_classes = [AllowAny]

   def post(self,request):
      serializer = VerifyOTPSerializer(data = request.data)
      serializer.is_valid(raise_exception=True)

      email = serializer.validated_data["email"]
      otp = serializer.validated_data["otp"]


      User = get_user_model()
      user = User.objects.create(email = email).first()

      if not user:
         return Response(
            {"detail" : "Invalid or expired otp"},
            status=status.HTTP_400_BAD_REQUEST
         )

      reset = PassReset.objects.filter(
         user = user,
         is_used = False
      ).order_by("-created_at").first()

      if timezone.now() - reset.created_at > timedelta(minutes=10):
         return Response(
            {"detail" : "OTP has expired. Please request a new one."},
           status = status.HTTP_400_BAD_REQUEST
         )
      if reset.attempts >= 5:
         return Response(
            {"detail" : "Too many attemps.Please request a new OTP."},
            status = status.HTTP_400_BAD_REQUEST
         )
      if not check_password(otp , reset.otp):
         reset.attempts += 1
         reset.save(update_fields=["attempts"])

         return Response(
            {"detail" : "Invalid or expired OTP."},
            status = status.HTTP_400_BAD_REQUEST
         )
      reset_token = signing.dumps({
    "user_id": user.id,
    "reset_id": reset.id
    })
      return Response(
    {
        "detail": "OTP verified successfully.",
        "reset_token": reset_token
    },
    status=status.HTTP_200_OK
)
      