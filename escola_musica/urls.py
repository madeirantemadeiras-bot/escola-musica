from django.contrib import admin
from django.urls import path
from django.shortcuts import redirect

from finance.dashboard import dashboard_admin_view


def home(request):
    return redirect('/admin/')


urlpatterns = [

    path(
        'dashboard/',
        dashboard_admin_view,
        name='dashboard'
    ),

    path('admin/', admin.site.urls),

    path('', home),

]