from rest_framework.permissions import BasePermission


class IsSelfObject(BasePermission):
    def has_object_permission(self, request, view, obj) -> bool:
        user = getattr(obj, "user", obj)
        return user == request.user
