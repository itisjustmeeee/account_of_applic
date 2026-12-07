from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import CustomUser, UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile

    can_delete = False
    extra = 0
    max_num = 1

    fields = (
        'role',
    )


@admin.register(CustomUser)
class UserAdmin(BaseUserAdmin):

    inlines = [
        UserProfileInline,
    ]


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'role',
    )

    list_filter = (
        'role',
    )

    search_fields = (
        'user__username',
    )

    ordering = (
        '-id',
    )

    list_per_page = 20

    list_select_related = (
        'user',
    )

    fields = (
        'user',
        'role',
    )
