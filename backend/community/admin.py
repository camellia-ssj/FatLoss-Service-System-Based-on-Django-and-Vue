from django.contrib import admin
from .models import Post, PostLike, Comment, CommentLike, Follow


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['author', 'content_preview', 'views', 'likes_count', 'created_at']
    search_fields = ['author__username', 'content']

    def content_preview(self, obj):
        return obj.content[:50]
    content_preview.short_description = '内容'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'post', 'text_preview', 'created_at']
    search_fields = ['author__username', 'text']

    def text_preview(self, obj):
        return obj.text[:50]
    text_preview.short_description = '评论'


admin.site.register(PostLike)
admin.site.register(CommentLike)
admin.site.register(Follow)
