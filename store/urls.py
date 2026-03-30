from django.urls import path
from . import views

urlpatterns = [
    path('products/', views.ProductListView.as_view(), name= 'product-list'),
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name= 'product-details'),
    path('cart/', views.CartView.as_view(), name= 'cart'),
    path('cart/items/<int:item_id>/', views.CartItemView.as_view(), name ='cart-item'),
    path('orders/', views.OrderView.as_view(), name='order'),
    path('orders/<int:order_id>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('products/<int:pk>/reviews/', views.ReviewView.as_view(),name= 'reviews'),
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('auth/register/', views.RegisterView.as_view(), name='register'),
]