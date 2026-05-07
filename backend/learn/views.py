from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.db.models import F
from django.shortcuts import get_object_or_404
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os
import uuid
import subprocess
import tempfile

from .models import (
    Course, CourseLike, CourseCollection, CourseComment, CourseCategory, Article,
    ArticleLike, ArticleCollection, ArticleComment
)
from .serializers import (
    CourseSerializer, CourseCommentSerializer, CourseCategorySerializer, ArticleSerializer,
    ArticleCommentSerializer
)


def _get_ffmpeg_path():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return 'ffmpeg'


def _transcode_to_h264(input_path, output_path):
    """Transcode video to H.264+AAC MP4 for browser compatibility."""
    ffmpeg = _get_ffmpeg_path()
    cmd = [
        ffmpeg, '-i', input_path,
        '-c:v', 'libx264', '-preset', 'fast', '-crf', '23',
        '-c:a', 'aac', '-b:a', '128k',
        '-movflags', '+faststart',
        '-y', output_path,
    ]
    subprocess.run(cmd, check=True, capture_output=True)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def courses(request):
    qs = Course.objects.filter(is_active=True).select_related('instructor', 'category').prefetch_related('likes', 'collections')
    category = request.query_params.get('category')
    search = request.query_params.get('search')
    if category and category != 'all':
        qs = qs.filter(category__slug=category)
    if search:
        qs = qs.filter(title__icontains=search) | qs.filter(description__icontains=search)
    return Response(CourseSerializer(qs, many=True, context={'request': request}).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk, is_active=True)
    comments = CourseComment.objects.filter(course=course).select_related('author')
    return Response({
        **CourseSerializer(course, context={'request': request}).data,
        'comments': CourseCommentSerializer(comments, many=True, context={'request': request}).data,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def record_play(request, pk):
    course = get_object_or_404(Course, pk=pk, is_active=True)
    Course.objects.filter(pk=pk).update(views=F('views') + 1)
    course.refresh_from_db()
    views = course.views
    if views >= 10000:
        views_display = f'{views / 10000:.1f}万'
    elif views >= 1000:
        views_display = f'{views / 1000:.1f}k'
    else:
        views_display = str(views)
    return Response({'views': views, 'views_display': views_display})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_course_like(request, pk):
    course = get_object_or_404(Course, pk=pk)
    like, created = CourseLike.objects.get_or_create(user=request.user, course=course)
    if not created:
        like.delete()
        return Response({'liked': False, 'likes': course.likes_count})
    return Response({'liked': True, 'likes': course.likes_count})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_course_collect(request, pk):
    course = get_object_or_404(Course, pk=pk)
    col, created = CourseCollection.objects.get_or_create(user=request.user, course=course)
    if not created:
        col.delete()
        return Response({'collected': False})
    return Response({'collected': True})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_course_comment(request, pk):
    course = get_object_or_404(Course, pk=pk)
    text = request.data.get('text', '').strip()
    if not text:
        return Response({'message': '评论内容不能为空'}, status=status.HTTP_400_BAD_REQUEST)
    comment = CourseComment.objects.create(author=request.user, course=course, text=text)
    return Response(CourseCommentSerializer(comment, context={'request': request}).data,
                    status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_collections(request):
    cols = CourseCollection.objects.filter(user=request.user).select_related(
        'course__instructor', 'course__category'
    ).prefetch_related('course__likes', 'course__collections')
    courses = [c.course for c in cols]
    return Response(CourseSerializer(courses, many=True, context={'request': request}).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_liked_courses(request):
    likes = CourseLike.objects.filter(user=request.user).select_related(
        'course__instructor', 'course__category'
    ).prefetch_related('course__likes', 'course__collections')
    courses = [item.course for item in likes]
    return Response(CourseSerializer(courses, many=True, context={'request': request}).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def course_categories(request):
    cats = CourseCategory.objects.all()
    return Response(CourseCategorySerializer(cats, many=True).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def articles(request):
    qs = Article.objects.all()
    return Response(ArticleSerializer(qs, many=True, context={'request': request}).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    comments = ArticleComment.objects.filter(article=article).select_related('author')
    return Response({
        **ArticleSerializer(article, context={'request': request}).data,
        'comments': ArticleCommentSerializer(comments, many=True, context={'request': request}).data,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_article_like(request, pk):
    article = get_object_or_404(Article, pk=pk)
    like, created = ArticleLike.objects.get_or_create(user=request.user, article=article)
    if not created:
        like.delete()
        return Response({'liked': False, 'likes': article.likes_count})
    return Response({'liked': True, 'likes': article.likes_count})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_article_collect(request, pk):
    article = get_object_or_404(Article, pk=pk)
    col, created = ArticleCollection.objects.get_or_create(user=request.user, article=article)
    if not created:
        col.delete()
        return Response({'collected': False})
    return Response({'collected': True})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_article_comment(request, pk):
    article = get_object_or_404(Article, pk=pk)
    text = request.data.get('text', '').strip()
    if not text:
        return Response({'message': '评论内容不能为空'}, status=status.HTTP_400_BAD_REQUEST)
    comment = ArticleComment.objects.create(author=request.user, article=article, text=text)
    return Response(ArticleCommentSerializer(comment, context={'request': request}).data,
                    status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def upload_video(request, pk):
    course = get_object_or_404(Course, pk=pk)
    video = request.FILES.get('video')
    if not video:
        return Response({'message': '请选择视频文件'}, status=status.HTTP_400_BAD_REQUEST)

    allowed_ext = {'.mp4', '.webm', '.ogg', '.mov', '.avi', '.mkv'}
    ext = os.path.splitext(video.name)[1].lower()
    if ext not in allowed_ext:
        return Response({'message': f'不支持的格式，请上传 {", ".join(allowed_ext)} 格式的视频'},
                        status=status.HTTP_400_BAD_REQUEST)

    if course.video_file:
        old_path = course.video_file.name
        if default_storage.exists(old_path):
            default_storage.delete(old_path)

    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp_in:
        for chunk in video.chunks():
            tmp_in.write(chunk)
        tmp_in_path = tmp_in.name

    output_name = f"videos/{course.id}_{uuid.uuid4().hex}.mp4"
    tmp_out_path = tmp_in_path.replace(ext, '_h264.mp4')

    try:
        _transcode_to_h264(tmp_in_path, tmp_out_path)
        with open(tmp_out_path, 'rb') as f:
            saved_path = default_storage.save(output_name, ContentFile(f.read()))
    except Exception:
        with open(tmp_in_path, 'rb') as f:
            saved_path = default_storage.save(output_name, ContentFile(f.read()))
    finally:
        for p in (tmp_in_path, tmp_out_path):
            if os.path.exists(p):
                os.unlink(p)

    course.video_file = saved_path
    course.save(update_fields=['video_file'])

    video_url = request.build_absolute_uri(default_storage.url(saved_path))
    return Response({'video_url': video_url, 'message': '视频上传成功'})
