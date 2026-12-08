from functools import wraps

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied

from .models import UserProfile


def is_app_admin(user):
    if not user.is_authenticated:
        return False

    if user.is_superuser:
        return True

    return UserProfile.objects.filter(
        user=user,
        role=UserProfile.RoleChoises.ADMIN,
    ).exists()


class AppAdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Разрешает доступ только администраторам приложения.
    """

    raise_exception = True

    def test_func(self):
        return is_app_admin(self.request.user)


def app_admin_required(view_func):
    """
    Декоратор для защиты функциональных представлений.
    """

    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not is_app_admin(request.user):
            raise PermissionDenied

        return view_func(request, *args, **kwargs)

    return wrapper
