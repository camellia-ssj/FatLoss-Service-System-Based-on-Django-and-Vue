from django.db import models
from django.conf import settings


ACHIEVEMENT_DEFINITIONS = [
    {'id': 1, 'icon': '🏆', 'name': '初出茅庐', 'description': '完成首次打卡', 'condition': 'checkIn', 'threshold': 1},
    {'id': 2, 'icon': '🔥', 'name': '连续7天', 'description': '连续打卡7天', 'condition': 'streak', 'threshold': 7},
    {'id': 3, 'icon': '💪', 'name': '减重达人', 'description': '成功减重5kg', 'condition': 'weightLoss', 'threshold': 5},
    {'id': 4, 'icon': '⭐', 'name': '社区之星', 'description': '获得100个点赞', 'condition': 'likes', 'threshold': 100},
    {'id': 5, 'icon': '🎖️', 'name': '坚持不懈', 'description': '连续打卡30天', 'condition': 'streak', 'threshold': 30},
    {'id': 6, 'icon': '👑', 'name': '终极目标', 'description': '达成减脂目标', 'condition': 'goalComplete', 'threshold': 1},
    {'id': 7, 'icon': '📚', 'name': '好学者', 'description': '完成10个课程', 'condition': 'coursesCompleted', 'threshold': 10},
    {'id': 8, 'icon': '✍️', 'name': '分享达人', 'description': '发布10条动态', 'condition': 'postsPublished', 'threshold': 10},
]


class Achievement(models.Model):
    achievement_id = models.IntegerField(unique=True, verbose_name='成就ID')
    icon = models.CharField(max_length=10, verbose_name='图标')
    name = models.CharField(max_length=100, verbose_name='成就名称')
    description = models.CharField(max_length=200, verbose_name='描述')
    condition = models.CharField(max_length=50, verbose_name='触发条件')
    threshold = models.IntegerField(default=1, verbose_name='阈值')

    class Meta:
        db_table = 'achievements_achievement'
        verbose_name = '成就'
        verbose_name_plural = '成就'

    def __str__(self):
        return self.name


class UserAchievement(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='user_achievements', verbose_name='用户')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, verbose_name='成就')
    unlocked_at = models.DateTimeField(auto_now_add=True, verbose_name='解锁时间')

    class Meta:
        unique_together = ('user', 'achievement')
        db_table = 'achievements_user_achievement'
        verbose_name = '用户成就'
        verbose_name_plural = '用户成就'

    def __str__(self):
        return f'{self.user.username} - {self.achievement.name}'
