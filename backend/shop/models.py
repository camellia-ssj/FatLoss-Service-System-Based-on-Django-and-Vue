from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=50, verbose_name='分类名称')
    slug = models.CharField(max_length=50, unique=True, verbose_name='标识')
    icon = models.CharField(max_length=10, default='🏪', verbose_name='图标')

    class Meta:
        db_table = 'shop_category'
        verbose_name = '商品分类'
        verbose_name_plural = '商品分类'

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name='商品名称')
    description = models.TextField(verbose_name='简介')
    full_description = models.TextField(blank=True, default='', verbose_name='详细描述')
    image = models.URLField(max_length=500, verbose_name='图片链接')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='价格')
    original_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='原价')
    discount = models.IntegerField(null=True, blank=True, verbose_name='折扣(%)')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='products', verbose_name='分类')
    sales = models.IntegerField(default=0, verbose_name='销量')
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=5.0, verbose_name='评分')
    stock = models.IntegerField(default=100, verbose_name='库存')
    specs = models.JSONField(default=list, blank=True, verbose_name='规格')
    is_active = models.BooleanField(default=True, verbose_name='上架')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        ordering = ['-created_at']
        db_table = 'shop_product'
        verbose_name = '商品'
        verbose_name_plural = '商品'

    def __str__(self):
        return self.name


class ProductReview(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', verbose_name='商品')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='用户')
    rating = models.DecimalField(max_digits=3, decimal_places=1, verbose_name='评分')
    content = models.TextField(verbose_name='评价内容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='评价时间')

    class Meta:
        ordering = ['-created_at']
        db_table = 'shop_product_review'
        unique_together = ('product', 'user')
        verbose_name = '商品评价'
        verbose_name_plural = '商品评价'


class Address(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='addresses', verbose_name='用户')
    name = models.CharField(max_length=50, verbose_name='收件人')
    phone = models.CharField(max_length=20, verbose_name='手机号')
    address = models.TextField(verbose_name='详细地址')
    is_default = models.BooleanField(default=False, verbose_name='默认地址')
    is_pinned = models.BooleanField(default=False, verbose_name='置顶地址')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        ordering = ['-is_pinned', '-created_at']
        db_table = 'shop_address'
        verbose_name = '收货地址'
        verbose_name_plural = '收货地址'

    def __str__(self):
        return f'{self.name} - {self.address}'


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', '待付款'),
        ('paid', '已付款'),
        ('shipping', '配送中'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
    ]
    PAYMENT_CHOICES = [
        ('wechat', '微信支付'),
        ('alipay', '支付宝'),
        ('card', '银行卡'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders', verbose_name='用户')
    order_no = models.CharField(max_length=30, unique=True, verbose_name='订单号')
    address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, verbose_name='收货地址')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='wechat', verbose_name='支付方式')
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='小计')
    shipping = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='运费')
    total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='总计')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='paid', verbose_name='状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='下单时间')

    class Meta:
        ordering = ['-created_at']
        db_table = 'shop_order'
        verbose_name = '订单'
        verbose_name_plural = '订单'

    def __str__(self):
        return self.order_no


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='订单')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, verbose_name='商品')
    product_name = models.CharField(max_length=200, verbose_name='商品名称')
    product_image = models.URLField(max_length=500, blank=True, verbose_name='商品图片')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='单价')
    quantity = models.IntegerField(default=1, verbose_name='数量')

    class Meta:
        db_table = 'shop_order_item'
        verbose_name = '订单商品'
        verbose_name_plural = '订单商品'

    def __str__(self):
        return f'{self.product_name} x{self.quantity}'


class CartItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart_items', verbose_name='用户')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='商品')
    quantity = models.IntegerField(default=1, verbose_name='数量')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='加入时间')

    class Meta:
        unique_together = ('user', 'product')
        db_table = 'shop_cart_item'
        verbose_name = '购物车'
        verbose_name_plural = '购物车'
