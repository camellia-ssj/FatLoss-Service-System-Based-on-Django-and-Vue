from django.urls import path
from . import views

urlpatterns = [
    path('courses/', views.courses, name='courses'),
    path('courses/my-collections/', views.my_collections, name='my_collections'),
    path('courses/my-liked/', views.my_liked_courses, name='my_liked_courses'),
    path('courses/<int:pk>/', views.course_detail, name='course_detail'),
    path('courses/<int:pk>/play/', views.record_play, name='record_play'),
    path('courses/<int:pk>/like/', views.toggle_course_like, name='toggle_course_like'),
    path('courses/<int:pk>/collect/', views.toggle_course_collect, name='toggle_course_collect'),
    path('courses/<int:pk>/comments/', views.add_course_comment, name='add_course_comment'),
    path('courses/<int:pk>/upload-video/', views.upload_video, name='upload_video'),
    path('categories/', views.course_categories, name='course_categories'),
    path('articles/', views.articles, name='articles'),
    path('articles/<int:pk>/', views.article_detail, name='article_detail'),
    path('articles/<int:pk>/like/', views.toggle_article_like, name='toggle_article_like'),
    path('articles/<int:pk>/collect/', views.toggle_article_collect, name='toggle_article_collect'),
    path('articles/<int:pk>/comments/', views.add_article_comment, name='add_article_comment'),
]
