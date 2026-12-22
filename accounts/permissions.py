from rest_framework.permissions import BasePermission

class IsOwner(BasePermission):

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "owner"

class IsManager(BasePermission):
    def has_permission(self , request):
        return request.user.is_authenticated and request.user.role == "Manager"

class IsCustomer(BasePermission):
    def has_permission(self, request):
        return request.user._is_authenticated and request.user.role == "Customer"