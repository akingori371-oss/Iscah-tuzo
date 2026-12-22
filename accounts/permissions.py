from rest_framework.permissions import BasePermission

class IsOwner(BasePermission):

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "owner"

class IsManager(BasePermission):
    def has_permission(self , request , view):
        return request.user.is_authenticated and request.user.role == "manager"

class IsCustomer(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "customer"

class IsManagerorOwner(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ["manager", "owner"]
