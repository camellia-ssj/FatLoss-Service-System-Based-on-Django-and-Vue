from django.contrib import admin
from django.core.files.base import ContentFile
import os
import uuid
import tempfile

from .models import (
    CourseCategory, Instructor, Course, CourseLike, CourseCollection, CourseComment,
    Article, ArticleLike, ArticleCollection, ArticleComment
)


@admin.register(CourseCategory)
class CourseCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon']


@admin.register(Instructor)
class InstructorAdmin(admin.ModelAdmin):
    list_display = ['name', 'title']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'level', 'views', 'is_active', 'created_at']
    list_filter = ['level', 'category', 'is_active']
    search_fields = ['title', 'description']
    list_editable = ['is_active']
    fieldsets = (
        ('基本信息', {'fields': ('title', 'description', 'full_description', 'category', 'instructor', 'level', 'duration')}),
        ('封面', {'fields': ('thumbnail',)}),
        ('视频', {
            'fields': ('video_file', 'video_url'),
            'description': '上传视频文件（推荐，会自动转码为H.264格式），或填写外部视频直链URL。上传视频文件后优先使用文件。'
        }),
        ('状态', {'fields': ('is_active', 'views')}),
    )

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if 'video_file' in form.changed_data and obj.video_file:
            from .views import _transcode_to_h264
            src_path = obj.video_file.path
            ext = os.path.splitext(src_path)[1].lower()
            tmp_out = tempfile.NamedTemporaryFile(suffix='.mp4', delete=False).name
            try:
                _transcode_to_h264(src_path, tmp_out)
                new_name = f"videos/{obj.id}_{uuid.uuid4().hex}.mp4"
                with open(tmp_out, 'rb') as f:
                    from django.core.files.storage import default_storage
                    old_name = obj.video_file.name
                    saved = default_storage.save(new_name, ContentFile(f.read()))
                    obj.video_file = saved
                    obj.save(update_fields=['video_file'])
                    if old_name != saved and default_storage.exists(old_name):
                        default_storage.delete(old_name)
            except Exception:
                pass
            finally:
                if os.path.exists(tmp_out):
                    os.unlink(tmp_out)


@admin.register(CourseComment)
class CourseCommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'course', 'text_preview', 'created_at']
    search_fields = ['author__username', 'text']

    def text_preview(self, obj):
        return obj.text[:50]
    text_preview.short_description = '评论'


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'tag', 'read_time', 'created_at']
    search_fields = ['title', 'content']
    fieldsets = (
        ('基本信息', {'fields': ('title', 'excerpt', 'content', 'image')}),
        ('展示信息', {'fields': ('icon', 'tag', 'read_time')}),
    )


@admin.register(ArticleComment)
class ArticleCommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'article', 'text_preview', 'created_at']
    search_fields = ['author__username', 'text']

    def text_preview(self, obj):
        return obj.text[:50]
    text_preview.short_description = '评论'


admin.site.register(CourseLike)
admin.site.register(CourseCollection)
admin.site.register(ArticleLike)
admin.site.register(ArticleCollection)
