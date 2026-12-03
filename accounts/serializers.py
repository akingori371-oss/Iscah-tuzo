from rest_framework import serializers
from django.contrib.auth import authenticate, get_user_model
from .models import User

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

        return data  

    
    
class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self,attrs):
        username = attrs.get("username")
        email = attrs.get("email")
        password = attrs.get("password")

        try:
            user = user.objects.get(username=username)
        except:
            raise serializers.ValidationError("Invalid Login credentials")

        if user.email != email:
            raise serializers.ValidationError("Invalid login credentials")

        authenticated_user = authenticate(
            username=username,
            password=password
        )

        if authenticated_user is None:
            raise serializers.ValidationError("Invalid login creadentials")

        attrs["user"] = authenticated_user()

        return attrs
