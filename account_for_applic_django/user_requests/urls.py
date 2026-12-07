from django.urls import path
from . import views

app_name = 'user_requests'

urlpatterns = [
    path('', views.UserRequestListView.as_view(), name='list'),
    path('create/', views.UserRequestCreateView.as_view(), name='create'),
    path(
        '<int:request_id>/',
        views.UserRequestDetailView.as_view(),
        name='detail',
    ),
    path(
        '<int:request_id>/edit/',
        views.UserRequestUpdateView.as_view(),
        name='edit'
    ),
    path(
        '<int:request_id>/change-status/',
        views.changeRequestStatus,
        name='change_status'
    ),
    path(
        '<int:request_id>/delete/',
        views.deleteRequest,
        name='delete'
    ),
]
