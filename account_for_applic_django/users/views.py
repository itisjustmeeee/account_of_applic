
from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.db import transaction
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin

from common.mixins import DataMixin

from .models import UserProfile, CustomUser
from .forms import CustomUserCreationForm, ProfileUpdateForm


class UserListView(DataMixin, ListView):
    model = UserProfile
    template_name = 'users/user_list.html'
    context_object_name = 'profiles'

    title = 'Пользователи'
    count_context_name = 'profiles_count'

    def get_queryset(self):
        return UserProfile.objects.select_related(
            'user'
        ).filter(
            user__is_active=True
        ).order_by('user__username')


@login_required
@permission_required('users.view_userprofile', raise_exception=True)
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


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('login')

    @transaction.atomic
    def form_valid(self, form):
        response = super().form_valid(form)

        UserProfile.objects.get_or_create(
            user=self.object,
            defaults={'role': UserProfile.RoleChoises.USER},
        )

        return response


@login_required
def profile(request):
    user_profile, created = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'role': UserProfile.RoleChoises.USER}
    )

    return render(
        request,
        'users/profile.html',
        {'profile': user_profile}
    )


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = ProfileUpdateForm
    template_name = 'users/profile_edit.html'
    success_url = reverse_lazy('users:profile')

    def get_object(self, queryset=None):
        return self.request.user
