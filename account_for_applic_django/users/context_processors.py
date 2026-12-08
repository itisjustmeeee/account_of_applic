from .permissions import is_app_admin


def user_permissions(request):
    return {
        'is_app_admin': is_app_admin(request.user)
    }
