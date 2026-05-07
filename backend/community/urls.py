from django.urls import path
from . import views

urlpatterns = [
    path('posts/', views.posts, name='posts'),
    path('posts/upload-image/', views.upload_post_image, name='upload_post_image'),
    path('posts/my/', views.my_posts, name='my_posts'),
    path('posts/liked/', views.my_liked_posts, name='my_liked_posts'),
    path('posts/favorited/', views.my_favorited_posts, name='my_favorited_posts'),
    path('posts/<int:pk>/', views.post_detail, name='post_detail'),
    path('posts/<int:pk>/like/', views.toggle_like, name='toggle_like'),
    path('posts/<int:pk>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('posts/<int:post_pk>/comments/', views.comments, name='comments'),
    path('comments/<int:pk>/like/', views.toggle_comment_like, name='toggle_comment_like'),
    path('follow/<int:user_id>/', views.toggle_follow, name='toggle_follow'),
    path('following/', views.my_following, name='my_following'),
    path('followers/', views.my_followers, name='my_followers'),
    path('mutuals/', views.my_mutuals, name='my_mutuals'),
    path('users/<int:user_id>/', views.user_profile, name='user_profile'),
]
