from django.urls import path
from . import views


app_name = 'category'

urlpatterns = [
    path('', views.CategoryListView.as_view(), name='list'),
    path('create/', views.CategoryCreateView.as_view(), name='create'),
    path(
        '<int:category_id>/edit/',
        views.CategoryUpdateView.as_view(),
        name='edit',
    ),
    path(
        '<int:category_id>/delete/',
        views.deleteCategory,
        name='delete',
    ),
]
