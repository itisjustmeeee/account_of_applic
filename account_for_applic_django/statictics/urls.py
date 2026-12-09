from django.urls import path
from . import views

app_name = 'statictics'

urlpatterns = [
    path('', views.StatisticsView.as_view(), name='list')
]
