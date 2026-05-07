from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('user/', views.get_user, name='get_user'),
    path('profile/', views.update_profile, name='update_profile'),
    path('avatar/', views.upload_avatar, name='upload_avatar'),
    path('check-in/', views.check_in, name='check_in'),
    path('stats/', views.get_stats, name='get_stats'),
]
