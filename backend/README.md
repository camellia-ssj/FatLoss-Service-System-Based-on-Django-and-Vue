# FitLife 后端服务

FitLife 后端基于 Django 5.2、Django REST Framework 和 Simple JWT 构建，为减脂助手前端提供用户认证、健康数据、社区互动、课程学习、商城和成就系统等接口。

## 功能模块

- 用户认证：注册、登录、JWT 鉴权、个人资料、头像上传、每日打卡。
- 健康数据：体重、饮食、运动、饮水、睡眠等记录管理，首页统计摘要，计划与目标管理。
- 社区互动：动态发布、图片上传、点赞、收藏、评论、关注、粉丝和用户主页。
- 学习内容：课程、文章、分类、视频播放记录、点赞、收藏和评论。
- 商城服务：商品分类、商品列表、购物车、收货地址和订单创建。
- 成就系统：成就列表查询和成就解锁检测。
- 管理后台：基于 Django Admin 的后台数据管理。

## 技术栈

- Python 3.10+
- Django 5.2
- Django REST Framework 3.15
- djangorestframework-simplejwt
- django-cors-headers
- MySQL 8.x
- Pillow

## 目录结构

```text
backend/
├── accounts/       # 用户、认证、资料和打卡
├── achievements/   # 成就定义和解锁
├── community/      # 社区动态、评论、点赞、收藏、关注
├── core/           # 健康记录、目标、每日计划和统计
├── fitapp/         # Django 项目配置、路由、ASGI/WSGI
├── fixtures/       # 初始化演示数据
├── learn/          # 课程、文章、分类、评论和收藏
├── media/          # 用户上传文件，生产环境不要直接提交
├── shop/           # 商品、购物车、地址和订单
├── create_admin.py # 创建默认管理员脚本
├── manage.py
└── requirements.txt
```

## 快速开始

### 1. 创建虚拟环境

```bash
python -m venv .venv
```

Windows PowerShell:

```bash
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

如果安装 `mysqlclient` 失败，请先确认本机已经安装 MySQL 开发库和编译工具。Windows 环境也可以使用匹配 Python 版本的预编译 wheel。

### 3. 准备数据库

当前配置默认连接本地 MySQL：

```text
数据库名: keep_fit
主机: localhost
端口: 3306
```

请先在 MySQL 中创建数据库：

```sql
CREATE DATABASE keep_fit DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

然后根据本机环境修改 `fitapp/settings.py` 中的 `DATABASES` 配置。公开上传到 GitHub 前，建议把数据库账号、密码、`SECRET_KEY`、`DEBUG` 等配置改为环境变量读取。

### 4. 初始化数据表和演示数据

```bash
python manage.py migrate
python manage.py loaddata fixtures/achievements.json fixtures/shop.json fixtures/learn.json
python create_admin.py
```

默认管理员账号由 `create_admin.py` 创建：

```text
用户名: admin
密码: admin123
```

公开部署或提交演示环境前请修改默认密码。

### 5. 启动服务

```bash
python manage.py runserver
```

默认地址：

```text
http://127.0.0.1:8000
```

管理后台：

```text
http://127.0.0.1:8000/admin/
```

## 认证方式

除注册、登录等公开接口外，接口默认需要携带 JWT：

```http
Authorization: Bearer <access_token>
```

登录和注册成功后，后端会返回前端持久化所需的 token 和用户信息。

## API 概览

### 用户认证 `/api/auth/`

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/auth/register/` | 用户注册 |
| POST | `/api/auth/login/` | 用户登录 |
| GET | `/api/auth/user/` | 获取当前用户信息 |
| PUT | `/api/auth/profile/` | 更新个人资料 |
| POST | `/api/auth/avatar/` | 上传头像 |
| POST | `/api/auth/check-in/` | 每日打卡 |
| GET | `/api/auth/stats/` | 获取个人统计数据 |

### 健康数据 `/api/core/`

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET / POST | `/api/core/records/` | 健康记录列表和新增 |
| GET / PUT / DELETE | `/api/core/records/<id>/` | 健康记录详情、更新和删除 |
| GET | `/api/core/summary/` | 首页统计摘要 |
| GET / POST | `/api/core/plans/` | 每日计划列表和新增 |
| PUT / DELETE | `/api/core/plans/<id>/` | 更新或删除每日计划 |
| GET / POST | `/api/core/goals/` | 目标列表和新增 |
| PUT / DELETE | `/api/core/goals/<id>/` | 更新或删除目标 |

### 社区 `/api/community/`

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET / POST | `/api/community/posts/` | 动态列表和发布动态 |
| POST | `/api/community/posts/upload-image/` | 上传动态图片 |
| GET | `/api/community/posts/my/` | 我的动态 |
| GET | `/api/community/posts/liked/` | 我点赞的动态 |
| GET | `/api/community/posts/favorited/` | 我收藏的动态 |
| GET / PUT / DELETE | `/api/community/posts/<id>/` | 动态详情、更新和删除 |
| POST | `/api/community/posts/<id>/like/` | 点赞或取消点赞 |
| POST | `/api/community/posts/<id>/favorite/` | 收藏或取消收藏 |
| GET / POST | `/api/community/posts/<id>/comments/` | 评论列表和发表评论 |
| POST | `/api/community/comments/<id>/like/` | 评论点赞 |
| POST | `/api/community/follow/<user_id>/` | 关注或取消关注 |
| GET | `/api/community/following/` | 我的关注 |
| GET | `/api/community/followers/` | 我的粉丝 |
| GET | `/api/community/mutuals/` | 互相关注 |
| GET | `/api/community/users/<user_id>/` | 用户主页 |

### 学习 `/api/learn/`

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/learn/categories/` | 学习分类 |
| GET | `/api/learn/courses/` | 课程列表 |
| GET | `/api/learn/courses/my-collections/` | 我收藏的课程 |
| GET | `/api/learn/courses/my-liked/` | 我点赞的课程 |
| GET | `/api/learn/courses/<id>/` | 课程详情 |
| POST | `/api/learn/courses/<id>/play/` | 记录课程播放 |
| POST | `/api/learn/courses/<id>/like/` | 课程点赞 |
| POST | `/api/learn/courses/<id>/collect/` | 课程收藏 |
| POST | `/api/learn/courses/<id>/comments/` | 课程评论 |
| POST | `/api/learn/courses/<id>/upload-video/` | 上传课程视频 |
| GET | `/api/learn/articles/` | 文章列表 |
| GET | `/api/learn/articles/<id>/` | 文章详情 |
| POST | `/api/learn/articles/<id>/like/` | 文章点赞 |
| POST | `/api/learn/articles/<id>/collect/` | 文章收藏 |
| POST | `/api/learn/articles/<id>/comments/` | 文章评论 |

### 商城 `/api/shop/`

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/shop/categories/` | 商品分类 |
| GET | `/api/shop/products/` | 商品列表 |
| GET | `/api/shop/products/<id>/` | 商品详情 |
| GET | `/api/shop/cart/` | 购物车 |
| POST | `/api/shop/cart/add/` | 加入购物车 |
| PUT / DELETE | `/api/shop/cart/<id>/` | 更新或删除购物车商品 |
| DELETE | `/api/shop/cart/clear/` | 清空购物车 |
| GET / POST | `/api/shop/addresses/` | 收货地址列表和新增 |
| PUT / DELETE | `/api/shop/addresses/<id>/` | 更新或删除地址 |
| GET / POST | `/api/shop/orders/` | 订单列表和创建订单 |

### 成就 `/api/achievements/`

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/achievements/` | 我的成就列表 |
| POST | `/api/achievements/check/` | 检查并解锁成就 |

## 前端联调

前端默认通过环境变量 `VITE_API_BASE_URL` 指向后端服务，例如：

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

后端已经允许本地 Vite 常用端口跨域访问，包括 `5173`、`5174`、`5175`。
