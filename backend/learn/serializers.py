from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Course, CourseLike, CourseCollection, CourseComment, CourseCategory, Instructor, Article, ArticleComment

User = get_user_model()


class InstructorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Instructor
        fields = ['id', 'name', 'title', 'bio', 'avatar']


class CourseCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseCategory
        fields = ['id', 'name', 'slug', 'icon']


class CourseCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username', read_only=True)
    avatar = serializers.CharField(source='author.avatar', read_only=True)
    time = serializers.SerializerMethodField()
    liked = serializers.SerializerMethodField()

    class Meta:
        model = CourseComment
        fields = ['id', 'author_name', 'avatar', 'text', 'likes', 'liked', 'time', 'created_at']
        read_only_fields = ['id', 'created_at', 'likes']

    def get_time(self, obj):
        from django.utils import timezone
        diff = timezone.now() - obj.created_at
        if diff.seconds < 3600:
            return f'{max(1, diff.seconds // 60)}分钟前'
        elif diff.days == 0:
            return f'{diff.seconds // 3600}小时前'
        elif diff.days < 30:
            return f'{diff.days}天前'
        return obj.created_at.strftime('%Y-%m-%d')

    def get_liked(self, obj):
        return False  # Simplified


class CourseSerializer(serializers.ModelSerializer):
    instructor = InstructorSerializer(read_only=True)
    category_name = serializers.CharField(source='category.slug', read_only=True)
    likes = serializers.IntegerField(source='likes_count', read_only=True)
    liked = serializers.SerializerMethodField()
    collected = serializers.SerializerMethodField()
    views_display = serializers.SerializerMethodField()
    video_url = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'description', 'full_description', 'thumbnail',
            'video_url', 'duration', 'level', 'views', 'views_display',
            'category', 'category_name', 'instructor', 'upload_date',
            'likes', 'liked', 'collected', 'created_at'
        ]

    def get_video_url(self, obj):
        if obj.video_file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.video_file.url)
            return obj.video_file.url
        return obj.video_url

    def get_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

    def get_collected(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.collections.filter(user=request.user).exists()
        return False

    def get_views_display(self, obj):
        if obj.views >= 10000:
            return f'{obj.views / 10000:.1f}万'
        elif obj.views >= 1000:
            return f'{obj.views / 1000:.1f}k'
        return str(obj.views)


class ArticleCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username', read_only=True)
    avatar = serializers.CharField(source='author.avatar', read_only=True)
    time = serializers.SerializerMethodField()
    liked = serializers.SerializerMethodField()

    class Meta:
        model = ArticleComment
        fields = ['id', 'author_name', 'avatar', 'text', 'likes', 'liked', 'time', 'created_at']
        read_only_fields = ['id', 'created_at', 'likes']

    def get_time(self, obj):
        from django.utils import timezone
        diff = timezone.now() - obj.created_at
        if diff.seconds < 3600:
            return f'{max(1, diff.seconds // 60)}分钟前'
        elif diff.days == 0:
            return f'{diff.seconds // 3600}小时前'
        elif diff.days < 30:
            return f'{diff.days}天前'
        return obj.created_at.strftime('%Y-%m-%d')

    def get_liked(self, obj):
        return False


class ArticleSerializer(serializers.ModelSerializer):
    likes = serializers.IntegerField(source='likes_count', read_only=True)
    liked = serializers.SerializerMethodField()
    collected = serializers.SerializerMethodField()

    class Meta:
        model = Article
        fields = [
            'id', 'title', 'excerpt', 'content', 'image', 'icon', 'tag',
            'read_time', 'likes', 'liked', 'collected', 'created_at'
        ]

    def get_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

    def get_collected(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.collections.filter(user=request.user).exists()
        return False
