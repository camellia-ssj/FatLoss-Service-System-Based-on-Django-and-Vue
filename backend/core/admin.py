from django.contrib import admin
from .models import HealthRecord, DailyPlan, Goal


@admin.register(HealthRecord)
class HealthRecordAdmin(admin.ModelAdmin):
    list_display = ['user', 'record_type', 'value', 'date', 'created_at']
    list_filter = ['record_type', 'date']
    search_fields = ['user__username']


@admin.register(DailyPlan)
class DailyPlanAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'time', 'completed', 'date']
    list_filter = ['completed', 'date']
    search_fields = ['user__username', 'title']


@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ['user', 'current_weight', 'target_weight', 'target_date', 'status']
    list_filter = ['status']
    search_fields = ['user__username']
