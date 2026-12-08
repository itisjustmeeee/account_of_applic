from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin
)


def can_view_all_requests(user):
    """Может ли пользователь просматривать все заявки."""
    return (
        user.is_authenticated
        and user.has_perm('user_requests.view_all_requests')
    )


def get_accessible_requests(user):
    """Возвращает заявки, доступные конкретному пользователю."""
    from user_requests.models import UserRequest

    requests = UserRequest.objects.select_related(
        'user',
        'category',
        'status',
    )

    if can_view_all_requests(user):
        return requests

    return requests.filter(user=user)


def can_edit_request(user, request_item):
    """Проверяет право редактирования заявки."""
    if not user.is_authenticated:
        return False

    if user.has_perm('user_requests.change_userrequest'):
        return True

    return (
        request_item.user_id == user.pk
        and user.has_perm('user_requests.change_own_request')
    )


def can_delete_request(user, request_item):
    """Проверяет право удаления заявки."""
    if not user.is_authenticated:
        return False

    if user.has_perm('user_requests.delete_userrequest'):
        return True

    return (
        request_item.user_id == user.pk
        and user.has_perm('user_requests.delete_own_request')
    )


class AppPermissionRequiredMixin(LoginRequiredMixin, PermissionRequiredMixin):
    raise_exception = True
