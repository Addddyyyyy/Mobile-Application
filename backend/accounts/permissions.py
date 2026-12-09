from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    message = "Only students can perform this action."

    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.role == "student")


class IsStaffRole(BasePermission):
    message = "Only records personnel or administrators can perform this action."

    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.is_staff_role)
