
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser, UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    fk_name = 'user'

    extra = 1
    max_num = 1
    can_delete = False

    fields = ('role',)

    verbose_name = 'Профиль пользователя'
    verbose_name_plural = 'Профиль пользователя'


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):

    inlines = (UserProfileInline,)

    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_staff',
        'is_active',
        'date_joined',
    )

    list_filter = (
        'is_staff',
        'is_superuser',
        'is_active',
        'groups',
    )

    search_fields = (
        'username',
        'first_name',
        'last_name',
        'email',
    )

    ordering = ('username',)


if admin.site.is_registered(CustomUser):
    admin.site.unregister(CustomUser)

admin.site.register(CustomUser, CustomUserAdmin)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'role',
    )

    list_filter = (
        'role',
    )

    search_fields = (
        'user__username',
        'user__email',
    )

    list_select_related = ('user',)

    autocomplete_fields = ('user',)
