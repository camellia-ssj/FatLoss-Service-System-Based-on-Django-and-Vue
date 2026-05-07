from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Achievement, UserAchievement, ACHIEVEMENT_DEFINITIONS
from .serializers import UserAchievementSerializer


def check_and_unlock(user):
    """Check all achievement conditions and unlock eligible ones."""
    from community.models import Post, PostLike
    from core.models import HealthRecord, Goal

    unlocked_ids = set(
        UserAchievement.objects.filter(user=user)
        .values_list('achievement__achievement_id', flat=True)
    )

    post_count = Post.objects.filter(author=user).count()
    total_likes = PostLike.objects.filter(post__author=user).count()

    weight_records = HealthRecord.objects.filter(user=user, record_type='weight').order_by('date')
    weight_loss = 0
    if weight_records.count() >= 2:
        weight_loss = float(weight_records.first().value) - float(weight_records.last().value)
        weight_loss = max(0, weight_loss)

    goal_completed = Goal.objects.filter(user=user, status='completed').exists()

    stats = {
        'checkIn': user.check_in_count,
        'streak': user.current_streak,
        'weightLoss': weight_loss,
        'likes': total_likes,
        'coursesCompleted': 0,
        'postsPublished': post_count,
        'goalComplete': 1 if goal_completed else 0,
    }

    newly_unlocked = []
    for defn in ACHIEVEMENT_DEFINITIONS:
        if defn['id'] in unlocked_ids:
            continue
        val = stats.get(defn['condition'], 0)
        if val >= defn['threshold']:
            try:
                ach = Achievement.objects.get(achievement_id=defn['id'])
                ua = UserAchievement.objects.create(user=user, achievement=ach)
                newly_unlocked.append(ua)
            except Achievement.DoesNotExist:
                pass
    return newly_unlocked


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_achievements(request):
    all_defs = ACHIEVEMENT_DEFINITIONS
    unlocked_map = {
        ua.achievement.achievement_id: ua.unlocked_at
        for ua in UserAchievement.objects.filter(user=request.user).select_related('achievement')
    }
    result = []
    for defn in all_defs:
        unlocked_at = unlocked_map.get(defn['id'])
        result.append({
            'id': defn['id'],
            'icon': defn['icon'],
            'name': defn['name'],
            'description': defn['description'],
            'condition': defn['condition'],
            'threshold': defn['threshold'],
            'unlocked': defn['id'] in unlocked_map,
            'unlockedAt': unlocked_at.isoformat() if unlocked_at else None,
        })
    return Response(result)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def check_achievements(request):
    newly = check_and_unlock(request.user)
    return Response({
        'newly_unlocked': [
            {'name': ua.achievement.name, 'icon': ua.achievement.icon}
            for ua in newly
        ]
    })
