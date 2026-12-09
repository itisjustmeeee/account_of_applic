from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('', views.UserListView.as_view(), name='list'),
    path(
        '<int:user_id>/',
        views.UserDetailView.as_view(),
        name='detail',
    ),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path(
        'profile/edit/',
        views.ProfileUpdateView.as_view(),
        name='profile_edit'
    ),
]
