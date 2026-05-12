from django.urls import path
from .dashboard import dashboard

urlpatterns = [
    path('dashboard/', dashboard, name='dashboard'),
]