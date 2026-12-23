from rest_framework import serializers
from django.contrib.auth import authenticate, get_user_model
from .models import User
from django.contrib.auth.password_validation import validate_password

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "password",
            "confirm_password",
        ]

    def create(self, validated_data):
        validated_data.pop("confirm_password")
        user = User.objects.create_user(**validated_data)
        return user  

    def validate(self,data):
        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError("Passwords do not match.")
        user_data = data.copy()
        user_data.pop("confirm_password")
        validate_password(data["password"], user=User(**user_data))

        return data  

    
    
class LoginSerializer(serializers.Serializer):

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self,attrs):
      
        email = attrs.get("email")
        password = attrs.get("password")

        authenticated_user = authenticate(
            email=email,
            password=password
        )

        if authenticated_user is None:
            raise serializers.ValidationError("Invalid login creadentials")

        attrs["user"] = authenticated_user

        return attrs

class PassResetSerializer(serializers.Serializer):
    email = serializers.EmailField()

class VerifyOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6,min_length=6)

class SetNewPassSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError("Passwords do not match.")

        validate_password(data["password"])

        return data

class ManagerAppointmentSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()

    def validate_user_id(self, value):
        try:
            user = User.objects.get(id=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found.")
        if user.role != "customer":
            raise serializers.ValidationError("User is not a customer.Only customers can be assigned as Managers.")
        return value

class ManagerDemotionSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    def validate_user_id(self, value):
        try:
            user = User.objects.get(id=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found.")

        if user.role != "manager":
            raise serializers.ValidationError("User is not a manager.Only managers can be demoted.")
        return value

    