from django.db import models
from django.conf import settings


class HealthRecord(models.Model):
    RECORD_TYPES = [
        ('height', '身高'),
        ('weight', '体重'),
        ('bust', '胸围'),
        ('waist', '腰围'),
        ('hip', '臀围'),
        ('bodyfat', '体脂率'),
        ('calories', '卡路里'),
        ('water', '饮水量'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='health_records', verbose_name='用户')
    record_type = models.CharField(max_length=20, choices=RECORD_TYPES, verbose_name='记录类型')
    value = models.DecimalField(max_digits=8, decimal_places=2, verbose_name='数值')
    date = models.DateField(verbose_name='日期')
    note = models.TextField(blank=True, default='', verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        ordering = ['-date', '-created_at']
        db_table = 'core_health_record'
        verbose_name = '健康记录'
        verbose_name_plural = '健康记录'

    def __str__(self):
        return f'{self.user.username} - {self.record_type}: {self.value} ({self.date})'


class DailyPlan(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='daily_plans', verbose_name='用户')
    title = models.CharField(max_length=200, verbose_name='计划标题')
    time = models.TimeField(verbose_name='时间')
    completed = models.BooleanField(default=False, verbose_name='是否完成')
    date = models.DateField(verbose_name='日期')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        ordering = ['time']
        db_table = 'core_daily_plan'
        verbose_name = '每日计划'
        verbose_name_plural = '每日计划'

    def __str__(self):
        return f'{self.user.username} - {self.title} ({self.date})'


class Goal(models.Model):
    STATUS_CHOICES = [
        ('active', '进行中'),
        ('completed', '已完成'),
        ('failed', '未完成'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='goals', verbose_name='用户')
    current_weight = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='当前体重(kg)')
    target_weight = models.DecimalField(max_digits=5, decimal_places=1, verbose_name='目标体重(kg)')
    target_date = models.DateField(verbose_name='目标日期')
    start_date = models.DateField(auto_now_add=True, verbose_name='开始日期')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name='状态')
    final_weight = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, verbose_name='最终体重(kg)')
    end_date = models.DateField(null=True, blank=True, verbose_name='结束日期')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        ordering = ['-created_at']
        db_table = 'core_goal'
        verbose_name = '减脂目标'
        verbose_name_plural = '减脂目标'

    def __str__(self):
        return f'{self.user.username} goal: {self.target_weight}kg by {self.target_date}'
