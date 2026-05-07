from django.db import models
from django.conf import settings


class CourseCategory(models.Model):
    name = models.CharField(max_length=50, verbose_name='分类名称')
    slug = models.CharField(max_length=50, unique=True, verbose_name='标识')
    icon = models.CharField(max_length=10, default='📚', verbose_name='图标')

    class Meta:
        db_table = 'learn_course_category'
        verbose_name = '课程分类'
        verbose_name_plural = '课程分类'

    def __str__(self):
        return self.name


class Instructor(models.Model):
    name = models.CharField(max_length=100, verbose_name='姓名')
    title = models.CharField(max_length=200, verbose_name='职称')
    bio = models.TextField(blank=True, verbose_name='简介')
    avatar = models.CharField(max_length=10, default='👨\u200d🏫', verbose_name='头像')

    class Meta:
        db_table = 'learn_instructor'
        verbose_name = '讲师'
        verbose_name_plural = '讲师'

    def __str__(self):
        return self.name


class Course(models.Model):
    LEVEL_CHOICES = [
        ('入门', '入门'),
        ('初级', '初级'),
        ('中级', '中级'),
        ('高级', '高级'),
    ]
    title = models.CharField(max_length=200, verbose_name='课程标题')
    description = models.TextField(verbose_name='简介')
    full_description = models.TextField(blank=True, default='', verbose_name='详细描述')
    thumbnail = models.URLField(max_length=500, verbose_name='封面图')
    video_url = models.URLField(max_length=500, blank=True, default='', verbose_name='视频链接')
    video_file = models.FileField(upload_to='videos/', blank=True, default='', verbose_name='视频文件')
    duration = models.CharField(max_length=20, verbose_name='时长')
    level = models.CharField(max_length=10, choices=LEVEL_CHOICES, default='初级', verbose_name='难度')
    views = models.IntegerField(default=0, verbose_name='播放量')
    category = models.ForeignKey(CourseCategory, on_delete=models.SET_NULL, null=True, related_name='courses', verbose_name='分类')
    instructor = models.ForeignKey(Instructor, on_delete=models.SET_NULL, null=True, blank=True, related_name='courses', verbose_name='讲师')
    upload_date = models.DateField(auto_now_add=True, verbose_name='上传日期')
    is_active = models.BooleanField(default=True, verbose_name='上架')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        ordering = ['-created_at']
        db_table = 'learn_course'
        verbose_name = '课程'
        verbose_name_plural = '课程'

    def __str__(self):
        return self.title

    @property
    def likes_count(self):
        return self.likes.count()


class CourseLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='用户')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='likes', verbose_name='课程')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='点赞时间')

    class Meta:
        unique_together = ('user', 'course')
        db_table = 'learn_course_like'
        verbose_name = '课程点赞'
        verbose_name_plural = '课程点赞'


class CourseCollection(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='course_collections', verbose_name='用户')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='collections', verbose_name='课程')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='收藏时间')

    class Meta:
        unique_together = ('user', 'course')
        db_table = 'learn_course_collection'
        verbose_name = '课程收藏'
        verbose_name_plural = '课程收藏'


class CourseComment(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='作者')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='course_comments', verbose_name='课程')
    text = models.TextField(verbose_name='评论内容')
    likes = models.IntegerField(default=0, verbose_name='点赞数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='评论时间')

    class Meta:
        ordering = ['-created_at']
        db_table = 'learn_course_comment'
        verbose_name = '课程评论'
        verbose_name_plural = '课程评论'

    def __str__(self):
        return f'{self.author.username}: {self.text[:50]}'


class Article(models.Model):
    title = models.CharField(max_length=200, verbose_name='标题')
    excerpt = models.TextField(verbose_name='摘要')
    content = models.TextField(blank=True, default='', verbose_name='正文')
    image = models.URLField(max_length=500, blank=True, default='', verbose_name='图片')
    icon = models.CharField(max_length=10, default='📖', verbose_name='图标')
    tag = models.CharField(max_length=50, blank=True, verbose_name='标签')
    read_time = models.CharField(max_length=20, default='5分钟阅读', verbose_name='阅读时长')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        ordering = ['-created_at']
        db_table = 'learn_article'
        verbose_name = '知识文章'
        verbose_name_plural = '知识文章'

    def __str__(self):
        return self.title

    @property
    def likes_count(self):
        return self.likes.count()


class ArticleLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='用户')
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='likes', verbose_name='知识文章')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='点赞时间')

    class Meta:
        unique_together = ('user', 'article')
        db_table = 'learn_article_like'
        verbose_name = '知识点赞'
        verbose_name_plural = '知识点赞'


class ArticleCollection(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='article_collections', verbose_name='用户')
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='collections', verbose_name='知识文章')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='收藏时间')

    class Meta:
        unique_together = ('user', 'article')
        db_table = 'learn_article_collection'
        verbose_name = '知识收藏'
        verbose_name_plural = '知识收藏'


class ArticleComment(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='作者')
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='article_comments', verbose_name='知识文章')
    text = models.TextField(verbose_name='评论内容')
    likes = models.IntegerField(default=0, verbose_name='点赞数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='评论时间')

    class Meta:
        ordering = ['-created_at']
        db_table = 'learn_article_comment'
        verbose_name = '知识评论'
        verbose_name_plural = '知识评论'

    def __str__(self):
        return f'{self.author.username}: {self.text[:50]}'
