from django.urls import path
from . import views

urlpatterns = [
    path('products/', views.products, name='products'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('categories/', views.categories, name='categories'),
    path('cart/', views.cart, name='cart'),
    path('cart/add/', views.add_to_cart, name='add_to_cart'),
    path('cart/<int:pk>/', views.cart_item, name='cart_item'),
    path('cart/clear/', views.clear_cart, name='clear_cart'),
    path('addresses/', views.addresses, name='addresses'),
    path('addresses/<int:pk>/', views.address_detail, name='address_detail'),
    path('orders/', views.orders, name='orders'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
]
