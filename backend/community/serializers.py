from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Post, PostLike, PostFavorite, Comment, CommentLike, Follow

User = get_user_model()


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'avatar', 'bio']


class ReplySerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    likes = serializers.IntegerField(source='likes_count', read_only=True)
    liked = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'author', 'text', 'likes', 'liked', 'created_at']

    def get_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.comment_likes.filter(user=request.user).exists()
        return False


class CommentSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    likes = serializers.IntegerField(source='likes_count', read_only=True)
    liked = serializers.SerializerMethodField()
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'author', 'text', 'likes', 'liked', 'replies', 'created_at']
        read_only_fields = ['id', 'author', 'created_at']

    def get_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.comment_likes.filter(user=request.user).exists()
        return False

    def get_replies(self, obj):
        if obj.parent is None:
            replies = obj.replies.all()
            return ReplySerializer(replies, many=True, context=self.context).data
        return []


class PostSerializer(serializers.ModelSerializer):
    user = AuthorSerializer(source='author', read_only=True)
    likes = serializers.IntegerField(source='likes_count', read_only=True)
    comments = serializers.IntegerField(source='comments_count', read_only=True)
    favorites = serializers.IntegerField(source='favorites_count', read_only=True)
    liked = serializers.SerializerMethodField()
    favorited = serializers.SerializerMethodField()
    following = serializers.SerializerMethodField()
    time = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ['id', 'user', 'content', 'tags', 'images', 'views',
                  'likes', 'comments', 'favorites', 'liked', 'favorited', 'following', 'time', 'created_at']
        read_only_fields = ['id', 'views', 'created_at']

    def get_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False

    def get_favorited(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.favorites.filter(user=request.user).exists()
        return False

    def get_following(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated and obj.author_id != request.user.id:
            return Follow.objects.filter(follower=request.user, following=obj.author).exists()
        return False

    def get_time(self, obj):
        from django.utils import timezone
        now = timezone.now()
        diff = now - obj.created_at
        if diff.seconds < 3600 and diff.days == 0:
            return f'{max(1, diff.seconds // 60)}分钟前'
        elif diff.days == 0:
            return f'{diff.seconds // 3600}小时前'
        elif diff.days == 1:
            return '1天前'
        elif diff.days < 30:
            return f'{diff.days}天前'
        else:
            return obj.created_at.strftime('%Y-%m-%d')


class UserProfileSerializer(serializers.ModelSerializer):
    posts_count = serializers.SerializerMethodField()
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    is_following = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'avatar', 'bio', 'posts_count', 'followers_count', 'following_count', 'is_following']

    def get_posts_count(self, obj):
        return obj.posts.count()

    def get_followers_count(self, obj):
        return obj.followers.count()

    def get_following_count(self, obj):
        return obj.following.count()

    def get_is_following(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated and request.user.id != obj.id:
            return Follow.objects.filter(follower=request.user, following=obj).exists()
        return False


class PostCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ['content', 'tags', 'images']

    def validate_images(self, value):
        return value or []


class FollowSerializer(serializers.ModelSerializer):
    following_user = AuthorSerializer(source='following', read_only=True)

    class Meta:
        model = Follow
        fields = ['id', 'following_user', 'created_at']
