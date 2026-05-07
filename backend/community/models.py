from django.db import models
from django.conf import settings


class Post(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='posts')
    content = models.TextField(verbose_name='内容')
    tags = models.JSONField(default=list, blank=True, verbose_name='标签')
    images = models.JSONField(default=list, blank=True, verbose_name='图片')
    views = models.IntegerField(default=0, verbose_name='浏览量')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='发布时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        ordering = ['-created_at']
        db_table = 'community_post'
        verbose_name = '帖子'
        verbose_name_plural = '帖子'

    def __str__(self):
        return f'{self.author.username}: {self.content[:50]}'

    @property
    def likes_count(self):
        return self.likes.count()

    @property
    def comments_count(self):
        return self.comments.filter(parent=None).count()

    @property
    def favorites_count(self):
        return self.favorites.count()


class PostLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='post_likes', verbose_name='用户')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes', verbose_name='帖子')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='点赞时间')

    class Meta:
        unique_together = ('user', 'post')
        db_table = 'community_post_like'
        verbose_name = '帖子点赞'
        verbose_name_plural = '帖子点赞'


class PostFavorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='post_favorites', verbose_name='用户')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='favorites', verbose_name='帖子')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='收藏时间')

    class Meta:
        unique_together = ('user', 'post')
        db_table = 'community_post_favorite'
        verbose_name = '帖子收藏'
        verbose_name_plural = '帖子收藏'


class Comment(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments', verbose_name='作者')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name='帖子')
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='replies', verbose_name='父评论')
    text = models.TextField(verbose_name='评论内容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='评论时间')

    class Meta:
        ordering = ['created_at']
        db_table = 'community_comment'
        verbose_name = '评论'
        verbose_name_plural = '评论'

    def __str__(self):
        return f'{self.author.username}: {self.text[:50]}'

    @property
    def likes_count(self):
        return self.comment_likes.count()


class CommentLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comment_likes', verbose_name='用户')
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='comment_likes', verbose_name='评论')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='点赞时间')

    class Meta:
        unique_together = ('user', 'comment')
        db_table = 'community_comment_like'
        verbose_name = '评论点赞'
        verbose_name_plural = '评论点赞'


class Follow(models.Model):
    follower = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='following', verbose_name='关注者')
    following = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='followers', verbose_name='被关注者')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='关注时间')

    class Meta:
        unique_together = ('follower', 'following')
        db_table = 'community_follow'
        verbose_name = '关注关系'
        verbose_name_plural = '关注关系'

    def __str__(self):
        return f'{self.follower.username} follows {self.following.username}'
