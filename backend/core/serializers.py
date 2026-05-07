from rest_framework import serializers
from .models import HealthRecord, DailyPlan, Goal


class HealthRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = HealthRecord
        fields = ['id', 'record_type', 'value', 'date', 'note', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate(self, attrs):
        if attrs.get('record_type') == 'water' and attrs.get('value') is not None and attrs['value'] <= 0:
            raise serializers.ValidationError({'value': '饮水量必须大于 0'})
        return attrs


class DailyPlanSerializer(serializers.ModelSerializer):
    time = serializers.TimeField(format='%H:%M')

    class Meta:
        model = DailyPlan
        fields = ['id', 'title', 'time', 'completed', 'date', 'created_at']
        read_only_fields = ['id', 'created_at']


class GoalSerializer(serializers.ModelSerializer):
    remaining = serializers.SerializerMethodField()
    progress = serializers.SerializerMethodField()

    class Meta:
        model = Goal
        fields = [
            'id', 'current_weight', 'target_weight', 'target_date',
            'start_date', 'status', 'final_weight', 'end_date',
            'remaining', 'progress', 'created_at'
        ]
        read_only_fields = ['id', 'start_date', 'created_at']

    def get_remaining(self, obj):
        return round(float(obj.current_weight) - float(obj.target_weight), 1)

    def get_progress(self, obj):
        total = float(obj.current_weight) - float(obj.target_weight)
        if total <= 0:
            return 100
        # Try to get latest weight record
        from core.models import HealthRecord
        latest = HealthRecord.objects.filter(
            user=obj.user, record_type='weight'
        ).order_by('-date').first()
        if latest:
            lost = float(obj.current_weight) - float(latest.value)
            return min(100, max(0, round((lost / total) * 100)))
        return 0
