from django.urls import path
from . import views

urlpatterns = [
    path('', views.my_achievements, name='my_achievements'),
    path('check/', views.check_achievements, name='check_achievements'),
]
