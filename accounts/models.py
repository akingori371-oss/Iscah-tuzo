from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    email = models.EmailField(unique=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username" , "first_name" , "last_name"]

    CHOICES_ROLES = [
        ("owner", "Owner"),
        ("manager", "Manager"),
        ("customer", "Customer"),
    ]

    role = models.CharField(max_length=10, choices=CHOICES_ROLES, default="customer")

    def __str__(self):
        return self.username

class PassReset(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE , related_name="pass_reset_otps")

    otp = models.CharField(max_length=128)
    created_at=models.DateTimeField(auto_now_add=True)
    attempts = models.PositiveBigIntegerField(default=0)
    is_used = models.BooleanField(default=False)

    def __str__(self):
        return f"Password reset OTP for {self.user.email}"
 