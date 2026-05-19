"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.http import HttpResponse
from .views import dashboard_view, coin_analysis_view, portfolio_view, screener_view, register_view, settings_view

def dummy_view(request):
    return HttpResponse(status=200)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', dashboard_view, name='dashboard'),
    path('analysis/', coin_analysis_view, name='analysis'),
    path('portfolio/', portfolio_view, name='portfolio'),
    path('screener/', screener_view, name='screener'),
    
    # Authentication & Settings
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', register_view, name='register'),
    path('settings/', settings_view, name='settings'),
    
    # Silence terminal 404 errors caused by previous projects / browser defaults
    path('favicon.ico', dummy_view),
    path('sw.js', dummy_view),
]
