from functools import wraps

from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("users:login")
        if not request.user.is_active or not request.user.is_staff:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper


def model_permission_required(permission, allow_staff=False):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                return redirect("users:login")
            if not user.is_active:
                raise PermissionDenied
            if user.is_superuser or user.has_perm(permission) or (allow_staff and user.is_staff):
                return view_func(request, *args, **kwargs)
            raise PermissionDenied
        return wrapper
    return decorator
