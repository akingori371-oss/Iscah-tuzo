from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    UserDetailView,
    RequestPasswordResetView,
    VerifyOTPView,
    SetNewPassView,
)
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework_simplejwt.views import TokenBlacklistView
from .views import ManagerAppointmentView , ManagerDemotionView

urlpatterns = [
    path("register/" , RegisterView.as_view() , name="register"),
    path("login/" , LoginView.as_view() , name="login"),
    path("refresh/" , TokenRefreshView.as_view() , name="token_refresh"),
    path("me/" , UserDetailView.as_view() , name="user_detail"),
    path("logout/" , TokenBlacklistView.as_view() , name="logout"),
    path("password-reset/", RequestPasswordResetView.as_view(), name="password_reset"),
    path("password-reset/verify/", VerifyOTPView.as_view(), name="verify_otp"),
    path("password-reset/confirm/", SetNewPassView.as_view(), name="set_new_password"),
    path("manager-appointment/", ManagerAppointmentView.as_view(), name="manager_appointment"),
    path("manager-demotion/", ManagerDemotionView.as_view(), name="manager_demotion"),
]
