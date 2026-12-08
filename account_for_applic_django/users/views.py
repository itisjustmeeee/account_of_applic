from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, CreateView
from django.urls import reverse_lazy
from django.db import transaction

from common.mixins import DataMixin

from .models import UserProfile, CustomUser
from .forms import CustomUserCreationForm, ProfileUpdateForm
from users.permissions import AppAdminRequiredMixin
from users.permissions import app_admin_required

from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import UpdateView
from django.contrib.auth.decorators import login_required


class UserListView(AppAdminRequiredMixin, DataMixin, ListView):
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


@app_admin_required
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
            defaults={'role': 'user'},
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
