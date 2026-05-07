from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import transaction
import uuid

from .models import Product, ProductReview, Category, Address, Order, OrderItem, CartItem
from .serializers import (
    ProductSerializer, ProductReviewSerializer, CategorySerializer,
    AddressSerializer, OrderSerializer, CartItemSerializer
)


# ─── Products ─────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def products(request):
    qs = Product.objects.filter(is_active=True).select_related('category')
    category = request.query_params.get('category')
    search = request.query_params.get('search')
    if category and category != 'all':
        qs = qs.filter(category__slug=category)
    if search:
        qs = qs.filter(name__icontains=search) | qs.filter(description__icontains=search)
    serializer = ProductSerializer(qs, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    reviews = ProductReview.objects.filter(product=product).select_related('user')
    return Response({
        **ProductSerializer(product).data,
        'reviews': ProductReviewSerializer(reviews, many=True).data,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def categories(request):
    cats = Category.objects.all()
    return Response(CategorySerializer(cats, many=True).data)


# ─── Cart ─────────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def cart(request):
    items = CartItem.objects.filter(user=request.user).select_related('product')
    return Response(CartItemSerializer(items, many=True).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_to_cart(request):
    product_id = request.data.get('product_id')
    quantity = int(request.data.get('quantity', 1))
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    item, created = CartItem.objects.get_or_create(
        user=request.user, product=product,
        defaults={'quantity': quantity}
    )
    if not created:
        item.quantity += quantity
        item.save()
    return Response(CartItemSerializer(item).data,
                    status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def cart_item(request, pk):
    item = get_object_or_404(CartItem, pk=pk, user=request.user)
    if request.method == 'PUT':
        item.quantity = request.data.get('quantity', item.quantity)
        item.save()
        return Response(CartItemSerializer(item).data)
    item.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def clear_cart(request):
    CartItem.objects.filter(user=request.user).delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Addresses ────────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def addresses(request):
    if request.method == 'GET':
        qs = Address.objects.filter(user=request.user)
        return Response(AddressSerializer(qs, many=True).data)
    serializer = AddressSerializer(data=request.data)
    if serializer.is_valid():
        addr = serializer.save(user=request.user)
        if addr.is_default:
            Address.objects.filter(user=request.user, is_default=True).exclude(pk=addr.pk).update(is_default=False)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def address_detail(request, pk):
    addr = get_object_or_404(Address, pk=pk, user=request.user)
    if request.method == 'PUT':
        serializer = AddressSerializer(addr, data=request.data, partial=True)
        if serializer.is_valid():
            updated = serializer.save()
            if updated.is_default:
                Address.objects.filter(user=request.user, is_default=True).exclude(pk=updated.pk).update(is_default=False)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    addr.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Orders ───────────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def orders(request):
    if request.method == 'GET':
        qs = Order.objects.filter(user=request.user).prefetch_related('items')
        return Response(OrderSerializer(qs, many=True).data)

    # Create order from cart or provided items
    address_id = request.data.get('address_id')
    payment_method = request.data.get('payment_method', 'wechat')
    items_data = request.data.get('items', [])  # [{product_id, quantity}]

    address = get_object_or_404(Address, pk=address_id, user=request.user)

    subtotal = 0
    order_items = []
    for item_data in items_data:
        product = get_object_or_404(Product, pk=item_data['product_id'])
        qty = int(item_data.get('quantity', 1))
        subtotal += float(product.price) * qty
        order_items.append((product, qty))

    shipping = 0 if subtotal >= 199 else 12
    total = subtotal + shipping
    order_no = 'FIT' + uuid.uuid4().hex[:12].upper()

    order = Order.objects.create(
        user=request.user,
        order_no=order_no,
        address=address,
        payment_method=payment_method,
        subtotal=round(subtotal, 2),
        shipping=shipping,
        total=round(total, 2),
    )
    for product, qty in order_items:
        OrderItem.objects.create(
            order=order,
            product=product,
            product_name=product.name,
            product_image=product.image,
            price=product.price,
            quantity=qty,
        )
        product.sales += qty
        product.save(update_fields=['sales'])

    # Clear cart after order
    CartItem.objects.filter(user=request.user).delete()

    return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related('items'),
        pk=pk,
        user=request.user
    )
    if request.method == 'GET':
        return Response(OrderSerializer(order).data)

    action = request.data.get('action')
    if action != 'cancel':
        return Response({'detail': '不支持的订单操作'}, status=status.HTTP_400_BAD_REQUEST)

    if order.status not in ['pending', 'paid']:
        return Response({'detail': '当前订单状态不能取消'}, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():
        order.status = 'cancelled'
        order.save(update_fields=['status'])
        for item in order.items.select_related('product'):
            if item.product:
                item.product.sales = max(0, item.product.sales - item.quantity)
                item.product.save(update_fields=['sales'])

    return Response(OrderSerializer(order).data)
