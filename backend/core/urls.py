from django.urls import path
from . import views

urlpatterns = [
    path('records/', views.health_records, name='health_records'),
    path('records/<int:pk>/', views.health_record_detail, name='health_record_detail'),
    path('summary/', views.health_summary, name='health_summary'),
    path('plans/', views.daily_plans, name='daily_plans'),
    path('plans/<int:pk>/', views.daily_plan_detail, name='daily_plan_detail'),
    path('goals/', views.goals, name='goals'),
    path('goals/<int:pk>/', views.goal_detail, name='goal_detail'),
]
