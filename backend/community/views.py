from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os
import uuid

from .models import Post, PostLike, PostFavorite, Comment, CommentLike, Follow
from .serializers import PostSerializer, PostCreateSerializer, CommentSerializer, UserProfileSerializer

User = get_user_model()


def serialize_social_users(users):
    return [{
        'id': user.id,
        'name': user.username,
        'avatar': user.avatar or '',
        'bio': user.bio or '',
        'posts': Post.objects.filter(author=user).count(),
        'followers': Follow.objects.filter(following=user).count(),
    } for user in users]


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def posts(request):
    if request.method == 'GET':
        filter_type = request.query_params.get('filter', 'latest')
        qs = Post.objects.select_related('author').prefetch_related('likes', 'comments', 'favorites').order_by('-created_at')
        if filter_type == 'following':
            following_ids = Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)
            qs = qs.filter(author_id__in=following_ids).order_by('-created_at')
        elif filter_type == 'hot':
            from django.db.models import Count
            qs = qs.annotate(like_count=Count('likes')).order_by('-like_count', '-created_at')
        return Response(PostSerializer(qs, many=True, context={'request': request}).data)

    serializer = PostCreateSerializer(data=request.data)
    if serializer.is_valid():
        post = serializer.save(author=request.user)
        return Response(PostSerializer(post, context={'request': request}).data, status=status.HTTP_201_CREATED)
    first_error = next(iter(serializer.errors.values()))[0]
    return Response({'message': str(first_error)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def upload_post_image(request):
    image_file = request.FILES.get('image')
    if not image_file:
        return Response({'message': '请选择图片'}, status=status.HTTP_400_BAD_REQUEST)
    ext = os.path.splitext(image_file.name)[1] or '.jpg'
    filename = f"posts/{request.user.id}_{uuid.uuid4().hex}{ext}"
    saved_path = default_storage.save(filename, ContentFile(image_file.read()))
    image_url = request.build_absolute_uri(default_storage.url(saved_path))
    return Response({'url': image_url})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    posts_qs = Post.objects.filter(author=user).select_related('author').prefetch_related('likes', 'comments', 'favorites').order_by('-created_at')
    return Response({
        'user': UserProfileSerializer(user, context={'request': request}).data,
        'posts': PostSerializer(posts_qs, many=True, context={'request': request}).data,
    })


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'GET':
        post.views += 1
        post.save(update_fields=['views'])
        return Response(PostSerializer(post, context={'request': request}).data)
    if post.author != request.user:
        return Response({'message': '无权限'}, status=status.HTTP_403_FORBIDDEN)
    if request.method == 'PUT':
        serializer = PostCreateSerializer(post, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(PostSerializer(post, context={'request': request}).data)
        first_error = next(iter(serializer.errors.values()))[0]
        return Response({'message': str(first_error)}, status=status.HTTP_400_BAD_REQUEST)
    post.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = PostLike.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
        return Response({'liked': False, 'likes': post.likes_count})
    return Response({'liked': True, 'likes': post.likes_count})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_favorite(request, pk):
    post = get_object_or_404(Post, pk=pk)
    favorite, created = PostFavorite.objects.get_or_create(user=request.user, post=post)
    if not created:
        favorite.delete()
        return Response({'favorited': False, 'favorites': post.favorites_count})
    return Response({'favorited': True, 'favorites': post.favorites_count})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_posts(request):
    qs = Post.objects.filter(author=request.user).select_related('author').prefetch_related('likes', 'comments', 'favorites').order_by('-created_at')
    return Response(PostSerializer(qs, many=True, context={'request': request}).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_liked_posts(request):
    liked_post_ids = PostLike.objects.filter(user=request.user).values_list('post_id', flat=True)
    qs = Post.objects.filter(id__in=liked_post_ids).select_related('author').prefetch_related('likes', 'comments', 'favorites').order_by('-created_at')
    return Response(PostSerializer(qs, many=True, context={'request': request}).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_favorited_posts(request):
    favorited_ids = PostFavorite.objects.filter(user=request.user).values_list('post_id', flat=True)
    qs = Post.objects.filter(id__in=favorited_ids).select_related('author').prefetch_related('likes', 'comments', 'favorites').order_by('-created_at')
    return Response(PostSerializer(qs, many=True, context={'request': request}).data)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def comments(request, post_pk):
    post = get_object_or_404(Post, pk=post_pk)
    if request.method == 'GET':
        qs = Comment.objects.filter(post=post, parent=None).select_related('author').prefetch_related('replies__author', 'replies__comment_likes', 'comment_likes')
        return Response(CommentSerializer(qs, many=True, context={'request': request}).data)
    parent_id = request.data.get('parent_id')
    parent = get_object_or_404(Comment, pk=parent_id, post=post) if parent_id else None
    text = request.data.get('text', '').strip()
    if not text:
        return Response({'message': '评论内容不能为空'}, status=status.HTTP_400_BAD_REQUEST)
    comment = Comment.objects.create(author=request.user, post=post, parent=parent, text=text)
    return Response(CommentSerializer(comment, context={'request': request}).data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_comment_like(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    like, created = CommentLike.objects.get_or_create(user=request.user, comment=comment)
    if not created:
        like.delete()
        return Response({'liked': False, 'likes': comment.likes_count})
    return Response({'liked': True, 'likes': comment.likes_count})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_follow(request, user_id):
    target = get_object_or_404(User, pk=user_id)
    if target == request.user:
        return Response({'message': '不能关注自己'}, status=status.HTTP_400_BAD_REQUEST)
    follow, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if not created:
        follow.delete()
        return Response({'following': False})
    return Response({'following': True})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_following(request):
    follows = Follow.objects.filter(follower=request.user).select_related('following')
    return Response(serialize_social_users([f.following for f in follows]))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_followers(request):
    follows = Follow.objects.filter(following=request.user).select_related('follower')
    return Response(serialize_social_users([f.follower for f in follows]))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_mutuals(request):
    following_ids = set(Follow.objects.filter(follower=request.user).values_list('following_id', flat=True))
    follower_ids = set(Follow.objects.filter(following=request.user).values_list('follower_id', flat=True))
    mutual_ids = list(following_ids & follower_ids)
    users = User.objects.filter(id__in=mutual_ids)
    return Response(serialize_social_users(users))
