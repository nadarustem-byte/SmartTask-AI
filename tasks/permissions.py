
from rest_framework.permissions import BasePermission


# =================================
# ADMIN PERMISSION
# =================================

class IsAdmin(BasePermission):
    """
    Allows access only to Admin users.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.groups.filter(name='Admin').exists()
        )


# =================================
# MANAGER PERMISSION
# =================================

class IsManager(BasePermission):
    """
    Allows access only to Manager users.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.groups.filter(name='Manager').exists()
        )


# =================================
# EMPLOYEE PERMISSION
# =================================

class IsEmployee(BasePermission):
    """
    Allows access only to Employee users.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.groups.filter(name='Employee').exists()
        )


# =================================
# ADMIN OR MANAGER PERMISSION
# =================================

class IsAdminOrManager(BasePermission):
    """
    Allows access to Admin and Manager users.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and (
                request.user.groups.filter(name='Admin').exists()
                or request.user.groups.filter(name='Manager').exists()
            )
        )


# =================================
# MANAGER OR EMPLOYEE PERMISSION
# =================================

class IsManagerOrEmployee(BasePermission):
    """
    Allows access to Manager and Employee users.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and (
                request.user.groups.filter(name='Manager').exists()
                or request.user.groups.filter(name='Employee').exists()
            )
        )


# =================================
# ANY AUTHENTICATED PROJECT USER
# =================================

class IsProjectUser(BasePermission):
    """
    Allows access to users who belong to one of the project roles.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.groups.filter(
                name__in=['Admin', 'Manager', 'Employee']
            ).exists()
        )
