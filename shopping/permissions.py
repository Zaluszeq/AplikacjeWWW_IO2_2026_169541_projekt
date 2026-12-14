from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    message = "Tylko administratorzy mogą modyfikować katalog produktów."

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)


class IsOwnerOrReadOnly(permissions.BasePermission):
    message = "Nie jesteś właścicielem tej listy zakupów."

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.owner == request.user


class IsListItemOwnerOrReadOnly(permissions.BasePermission):
    message = "Nie masz uprawnień do tej pozycji listy."

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.shopping_list.owner == request.user