from django.urls import path
from . import views

app_name = 'answers'

urlpatterns = [
    path('', views.AnswerRequestListView.as_view(), name='list'),
    path(
        '<int:request_id>/',
        views.AnswerCreateView.as_view(),
        name='add',
    ),
    path(
        'requests/<int:request_id>/edit/',
        views.AnswerUpdateView.as_view(),
        name='edit'
    ),
    path(
        'requests/<int:request_id>/delete/',
        views.deleteAnswer,
        name='delete'
    ),
]
