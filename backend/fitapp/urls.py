from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

admin.site.site_header = '减脂助手管理后台'
admin.site.site_title = '减脂助手'
admin.site.index_title = '数据管理'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/core/', include('core.urls')),
    path('api/community/', include('community.urls')),
    path('api/shop/', include('shop.urls')),
    path('api/learn/', include('learn.urls')),
    path('api/achievements/', include('achievements.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
