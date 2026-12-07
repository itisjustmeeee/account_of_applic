from django.shortcuts import render, get_object_or_404
from .models import UserProfile
from django.views.generic import ListView


class UserListView(ListView):
    model = UserProfile
    template_name = 'users/user_list.html'
    context_object_name = 'profiles'
    paginate_by = 10

    def get_queryset(self):
        return UserProfile.objects.select_related(
            'user'
        ).filter(
            user__is_active=True
        ).order_by('user__username')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["profiles_count"] = context['paginator'].count

        return context


def user_detail(request, user_id):
    profile = get_object_or_404(
        UserProfile.objects.select_related('user'),
        user_id=user_id,
        user__is_active=True
    )

    return render(
        request,
        'users/user_detail.html',
        {
            'profile': profile
        }
    )

    """superuser - new_superuser, sas@gmail.com, 1328Hg9LkpRa5"""
