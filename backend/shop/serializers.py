from rest_framework import serializers
from .models import Product, ProductReview, Category, Address, Order, OrderItem, CartItem


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'icon']


class ProductReviewSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='user.username', read_only=True)
    avatar = serializers.CharField(source='user.avatar', read_only=True)
    date = serializers.DateField(source='created_at', read_only=True)

    class Meta:
        model = ProductReview
        fields = ['id', 'name', 'avatar', 'rating', 'content', 'date']
        read_only_fields = ['id']


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.slug', read_only=True)
    sales_display = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'description', 'full_description', 'image',
            'price', 'original_price', 'discount', 'category', 'category_name',
            'sales', 'sales_display', 'rating', 'stock', 'specs', 'created_at'
        ]

    def get_sales_display(self, obj):
        if obj.sales >= 10000:
            return f'{obj.sales / 10000:.1f}万'
        elif obj.sales >= 1000:
            return f'{obj.sales / 1000:.1f}k'
        return str(obj.sales)


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ['id', 'name', 'phone', 'address', 'is_default', 'is_pinned', 'created_at']
        read_only_fields = ['id', 'created_at']


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_name', 'product_image', 'price', 'quantity']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    address_detail = AddressSerializer(source='address', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_no', 'address', 'address_detail', 'payment_method',
            'subtotal', 'shipping', 'total', 'status', 'items', 'created_at'
        ]
        read_only_fields = ['id', 'order_no', 'created_at']


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity', 'created_at']
        read_only_fields = ['id', 'created_at']
