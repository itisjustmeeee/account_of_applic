
def user_permissions(request):
    user = request.user

    if not user.is_authenticated:
        return {
            'is_app_admin': False,
        }

    return {
        'is_app_admin': user.has_perm(
            'user_requests.view_all_requests'
        ),
    }
