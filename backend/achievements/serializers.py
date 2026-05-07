from rest_framework import serializers
from .models import Achievement, UserAchievement, ACHIEVEMENT_DEFINITIONS


class AchievementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Achievement
        fields = ['id', 'achievement_id', 'icon', 'name', 'description', 'condition', 'threshold']


class UserAchievementSerializer(serializers.ModelSerializer):
    achievement = AchievementSerializer(read_only=True)

    class Meta:
        model = UserAchievement
        fields = ['id', 'achievement', 'unlocked_at']
