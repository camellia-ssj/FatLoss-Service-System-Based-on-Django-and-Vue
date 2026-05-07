from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.utils import timezone
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from datetime import timedelta
import os
import uuid

from .models import User
from .serializers import (
    UserSerializer, RegisterSerializer, LoginSerializer,
    UpdateProfileSerializer, AvatarUploadSerializer, get_tokens_for_user
)


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        tokens = get_tokens_for_user(user)
        return Response({
            'token': tokens['token'],
            'refresh': tokens['refresh'],
            'user': UserSerializer(user).data,
        }, status=status.HTTP_201_CREATED)
    first_error = next(iter(serializer.errors.values()))[0]
    return Response({'message': str(first_error)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        tokens = get_tokens_for_user(user)
        return Response({
            'token': tokens['token'],
            'refresh': tokens['refresh'],
            'user': UserSerializer(user).data,
        })
    first_error = next(iter(serializer.errors.values()))[0]
    return Response({'message': str(first_error)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    serializer = UpdateProfileSerializer(
        request.user, data=request.data,
        partial=True, context={'request': request}
    )
    if serializer.is_valid():
        serializer.save()
        return Response(UserSerializer(request.user).data)
    first_error = next(iter(serializer.errors.values()))[0]
    return Response({'message': str(first_error)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def upload_avatar(request):
    serializer = AvatarUploadSerializer(data=request.data)
    if not serializer.is_valid():
        first_error = next(iter(serializer.errors.values()))[0]
        return Response({'message': str(first_error)}, status=status.HTTP_400_BAD_REQUEST)

    avatar_file = serializer.validated_data['avatar']
    ext = os.path.splitext(avatar_file.name)[1] or '.jpg'
    filename = f"avatars/{request.user.id}_{uuid.uuid4().hex}{ext}"
    saved_path = default_storage.save(filename, ContentFile(avatar_file.read()))
    avatar_url = request.build_absolute_uri(default_storage.url(saved_path))
    request.user.avatar = avatar_url
    request.user.save(update_fields=['avatar'])
    return Response(UserSerializer(request.user).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def check_in(request):
    user = request.user
    today = timezone.localdate()

    if user.last_check_in == today:
        return Response({'message': '今天已经打卡了'}, status=status.HTTP_400_BAD_REQUEST)

    from core.models import HealthRecord
    water_record = HealthRecord.objects.filter(user=user, record_type='water', date=today).first()
    today_water = float(water_record.value) if water_record else 0

    if today_water < 2000:
        return Response({'message': '今日饮水还未达到 2000ml，暂时不能打卡'}, status=status.HTTP_400_BAD_REQUEST)

    if user.last_check_in == today - timedelta(days=1):
        user.current_streak += 1
    else:
        user.current_streak = 1

    user.check_in_count += 1
    user.last_check_in = today
    user.save(update_fields=['check_in_count', 'current_streak', 'last_check_in'])

    return Response({
        'message': '打卡成功',
        'check_in_count': user.check_in_count,
        'current_streak': user.current_streak,
        'today_water': today_water,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_stats(request):
    user = request.user
    from community.models import Post, PostLike, Follow
    from core.models import HealthRecord
    from learn.models import CourseLike, CourseCollection

    post_count = Post.objects.filter(author=user).count()
    total_likes = PostLike.objects.filter(post__author=user).count()
    following_count = Follow.objects.filter(follower=user).count()
    follower_count = Follow.objects.filter(following=user).count()
    mutual_count = Follow.objects.filter(follower=user, following__followers__follower=user).count()
    liked_posts_count = PostLike.objects.filter(user=user).count()
    favorited_posts_count = Post.objects.filter(favorites__user=user).count()
    liked_courses_count = CourseLike.objects.filter(user=user).count()
    collected_courses_count = CourseCollection.objects.filter(user=user).count()

    records = HealthRecord.objects.filter(user=user, record_type='weight').order_by('-date', '-created_at')
    weight_loss = 0
    if records.count() >= 2:
        earliest_record = records.last()
        latest_record = records.first()
        weight_loss = float(earliest_record.value) - float(latest_record.value)
        weight_loss = max(0, round(weight_loss, 1))

    return Response({
        'check_in_count': user.check_in_count,
        'current_streak': user.current_streak,
        'posts_published': post_count,
        'total_likes': total_likes,
        'weight_loss': weight_loss,
        'following_count': following_count,
        'follower_count': follower_count,
        'mutual_count': mutual_count,
        'liked_posts_count': liked_posts_count,
        'favorited_posts_count': favorited_posts_count,
        'liked_courses_count': liked_courses_count,
        'collected_courses_count': collected_courses_count,
    })
