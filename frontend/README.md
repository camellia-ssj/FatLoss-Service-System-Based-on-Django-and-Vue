# FitLife 前端项目

FitLife 前端基于 Vue 3 和 Vite 构建，是一个面向减脂管理场景的单页应用，配合 Django 后端提供健康数据记录、学习内容、社区互动、商城和个人中心等功能。

## 功能模块

- 用户认证：登录、注册、登录态持久化和路由守卫。
- 数据看板：首页摘要、每日打卡、健康记录、目标管理和每日计划。
- 健康记录：体重、饮食、运动、饮水、睡眠等记录新增、查询和删除。
- 学习中心：课程、文章、分类筛选、详情页、点赞、收藏、评论和视频播放。
- 社区互动：动态列表、动态发布、图片上传、点赞、收藏、评论、关注和用户主页。
- 商城：商品分类、商品详情、购物车、收货地址管理、订单创建、订单列表、订单详情和取消订单。
- 个人中心：资料展示、资料编辑、头像上传、关注/粉丝、订单入口、点赞/收藏、历史记录和成就统计。

## 技术栈

- Vue 3
- Vite 5
- Vue Router 4
- Pinia
- Axios
- Element Plus
- `@element-plus/icons-vue`

## 目录结构

```text
frontend/
├── src/
│   ├── api/          # 早期接口封装，部分旧页面使用
│   ├── assets/       # 全局样式和静态资源
│   ├── components/   # 公共组件
│   ├── layouts/      # 页面布局
│   ├── router/       # 路由配置和路由守卫
│   ├── services/     # Axios 实例和统一拦截器
│   ├── stores/       # Pinia 状态管理
│   ├── styles/       # 样式文件
│   ├── utils/        # 工具函数和旧请求封装
│   └── views/        # 页面视图
├── index.html
├── package.json
├── vite.config.js
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
npm install
```

如果在全新环境中提示 `element-plus` 或 `@element-plus/icons-vue` 找不到，请先补装依赖：

```bash
npm install element-plus @element-plus/icons-vue
```

### 2. 配置后端地址

在 `frontend/.env` 中配置后端服务地址：

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

后端服务启动后，前端请求会访问类似下面的接口：

```text
http://127.0.0.1:8000/api/auth/login/
```

### 3. 启动开发服务

```bash
npm run dev
```

Vite 当前配置默认监听：

```text
http://localhost:5173
```

如果端口被占用，Vite 会提示使用新的端口。请确认后端 `CORS_ALLOWED_ORIGINS` 中包含对应前端地址。

### 4. 构建生产版本

```bash
npm run build
```

构建产物会输出到：

```text
dist/
```

### 5. 本地预览生产构建

```bash
npm run preview
```

## 主要路由

| 路径 | 页面 | 说明 |
| --- | --- | --- |
| `/auth` | 登录 / 注册 | 游客访问入口 |
| `/dashboard` | 数据看板 | 首页摘要、打卡、计划、目标和快捷记录 |
| `/dashboard/goals` | 目标列表 | 查看和管理减脂目标 |
| `/learn` | 学习中心 | 课程和文章列表 |
| `/learn/course/:id` | 课程详情 | 视频播放、点赞、收藏和评论 |
| `/learn/article/:id` | 文章详情 | 文章阅读、点赞、收藏和评论 |
| `/community` | 社区 | 动态列表和互动 |
| `/community/publish` | 发布动态 | 发布文字和图片动态 |
| `/community/post/:id` | 动态详情 | 动态内容和评论 |
| `/community/user/:id` | 用户主页 | 查看其他用户主页 |
| `/shop` | 商城 | 商品列表、购物车和下单 |
| `/shop/addresses` | 收货地址 | 新增、修改、删除、默认地址和置顶地址 |
| `/shop/orders` | 我的订单 | 查看订单列表 |
| `/shop/orders/:id` | 订单详情 | 查看订单详情和取消订单 |
| `/shop/product/:id` | 商品详情 | 商品详情和加入购物车 |
| `/me` | 个人中心 | 个人资料、订单数量、统计、关注和收藏 |
| `/me/edit` | 编辑资料 | 修改个人资料和上传头像 |
| `/me/records` | 健康记录 | 新增和查看健康记录 |
| `/me/records/history` | 历史记录 | 查看和删除历史记录 |

除 `/auth` 外，主要业务页面均需要登录。未登录访问受保护页面时会自动跳转到 `/auth`。

## 接口与鉴权

前端统一 Axios 实例位于 `src/services/api.js`。它会读取本地存储中的 `fitmate_token`，并在请求头中添加：

```http
Authorization: Bearer <token>
```

登录成功后，用户信息和 token 会保存到：

```text
localStorage.fitmate_token
localStorage.fitmate_user
```

接口基础地址由 `VITE_API_BASE_URL` 控制。页面中调用的主要后端模块包括：

- `/api/auth/`
- `/api/core/`
- `/api/community/`
- `/api/learn/`
- `/api/shop/`
- `/api/achievements/`

### 商城相关接口

商城页面主要使用以下接口：

| 接口 | 方法 | 说明 |
| --- | --- | --- |
| `/api/shop/categories/` | `GET` | 商品分类 |
| `/api/shop/products/` | `GET` | 商品列表，支持分类和搜索 |
| `/api/shop/products/:id/` | `GET` | 商品详情 |
| `/api/shop/cart/` | `GET` | 当前用户购物车 |
| `/api/shop/cart/add/` | `POST` | 加入购物车 |
| `/api/shop/cart/:id/` | `PUT` / `DELETE` | 修改或删除购物车商品 |
| `/api/shop/addresses/` | `GET` / `POST` | 地址列表和新增地址 |
| `/api/shop/addresses/:id/` | `PUT` / `DELETE` | 修改或删除地址 |
| `/api/shop/orders/` | `GET` / `POST` | 订单列表和创建订单 |
| `/api/shop/orders/:id/` | `GET` / `PATCH` | 订单详情和取消订单 |

地址字段中 `is_default` 表示下单默认选择的地址，`is_pinned` 只表示列表置顶，两者互不影响。置顶地址可以有多个；默认地址同一用户只保留一个。

取消订单时前端会向 `/api/shop/orders/:id/` 发送：

```json
{ "action": "cancel" }
```

后端仅允许 `pending` 和 `paid` 状态的订单取消，取消后状态变为 `cancelled`。

## 开发说明

- 路由配置集中在 `src/router/index.js`。
- 登录态和用户资料集中在 `src/stores/auth.js`。
- 当前主要页面使用 `src/services/api.js` 发起请求。
- `src/api/` 和 `src/utils/request.js` 为早期接口封装，仍被 `src/stores/user.js` 引用；后续维护建议逐步统一到 `src/services/api.js`。
- 样式入口为 `src/assets/global.css`，另有 `src/styles/main.scss`。

## 后端联调顺序

1. 启动 MySQL，并确认后端数据库配置正确。
2. 在 `backend/` 执行迁移和数据导入。
   ```bash
   python manage.py migrate
   ```
   当前商城地址置顶功能依赖 `shop.0003_address_is_pinned` 迁移。
3. 启动后端服务：`python manage.py runserver`。
4. 在 `frontend/.env` 中确认 `VITE_API_BASE_URL` 指向后端地址。
5. 在 `frontend/` 启动前端服务：`npm run dev`。
6. 访问 `http://localhost:5173`，注册或使用演示账号登录。

## 商城业务流程

1. 在 `/shop` 浏览商品并加入购物车。
2. 打开购物车浮层查看商品名称、数量、小计和默认收货地址。
3. 点击“管理地址”进入 `/shop/addresses`，维护地址、默认地址和置顶地址。
4. 提交订单后自动跳转到 `/shop/orders/:id` 查看订单详情。
5. 在 `/shop/orders` 查看历史订单列表，也可以从个人中心顶部“订单”统计入口进入。
6. 在订单详情页可取消待付款或已付款订单。
