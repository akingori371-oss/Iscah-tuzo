from django.urls import path
from .views import RegisterView , LoginView , UserDetailView
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework_simplejwt.views import TokenBlacklistView

urlpatterns = [
    path("register/" , RegisterView.as_view() , name="register"),
    path("login/" , LoginView.as_view() , name="login"),
    path("refresh/" , TokenRefreshView.as_view() , name="token_refresh"),
    path("me/" , UserDetailView.as_view() , name="user_detail"),
    path("logout/" , TokenBlacklistView.as_view() , name="logout"),
]
