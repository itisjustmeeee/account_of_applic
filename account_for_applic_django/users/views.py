
from django.views.generic import (
    ListView,
    CreateView,
    UpdateView,
    DetailView,
    TemplateView
)
from django.urls import reverse_lazy
from django.db import transaction

from common.mixins import DataMixin

from .models import UserProfile, CustomUser
from .forms import CustomUserCreationForm, ProfileUpdateForm

from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin
)

from django.contrib.auth.models import Group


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


class UserDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView
):
    model = UserProfile
    template_name = 'users/user_detail.html'
    context_object_name = 'profile'

    permission_required = 'users.view_userprofile'
    raise_exception = True

    slug_field = 'user_id'
    slug_url_kwarg = 'user_id'

    def get_queryset(self):
        return (
            UserProfile.objects
            .select_related('user')
            .prefetch_related('user__groups')
            .filter(user__is_active=True)
        )


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('login')

    @transaction.atomic
    def form_valid(self, form):
        group = Group.objects.get(name='Пользователи')

        response = super().form_valid(form)

        self.object.groups.add(group)

        UserProfile.objects.get_or_create(
            user=self.object,
            defaults={
                'role': UserProfile.RoleChoises.USER,
            },
        )

        return response


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'users/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        user_profile, created = UserProfile.objects.get_or_create(
            user=self.request.user,
            defaults={
                'role': UserProfile.RoleChoises.USER
            }
        )

        context['profile'] = user_profile

        return context


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = ProfileUpdateForm
    template_name = 'users/profile_edit.html'
    success_url = reverse_lazy('users:profile')

    def get_object(self, queryset=None):
        return self.request.user
