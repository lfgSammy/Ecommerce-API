from rest_framework import serializers
from .models import Category, Product, Cart,CartItem,Order,OrderItem,Review,Payment
from users.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','email', 'bio', 'profile_picture', 'phone_number']
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id','name', 'slug', 'description']
class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only= True)
    created_by = UserSerializer(read_only= True)
    class Meta:
        model = Product
        fields = ['id','name', 'description', 'status', 'price', 'stock',
                   'category', 'created_by', 'created_at']

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset = Product.objects.all(), source = 'product', write_only = True
    )
    total = serializers.SerializerMethodField()

    def get_total(self, obj):
        return obj.get_total()
    
    class Meta:
        model = CartItem
        fields = ['id','product','product_id', 'quantity', 'total']

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many= True, read_only= True)
    cart_total = serializers.SerializerMethodField()
    def get_cart_total(self, obj):
        return obj.get_cart_total()
    
    class Meta:
        model = Cart
        fields = ['id','items', 'cart_total']

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only = True)
    total = serializers.SerializerMethodField()

    def get_total(self, obj):
        return obj.get_total()
    class Meta:
        model = OrderItem
        fields = ['id','product', 'quantity', 'price_at_purchase', 'total']
    
class OrderSerializer(serializers.ModelSerializer):
    order_items = OrderItemSerializer(many= True, read_only = True)
    order_total = serializers.SerializerMethodField()

    def get_order_total(self, obj):
        return obj.get_order_total()
    
    class Meta:
        model = Order
        fields = ['id', 'user', 'status','shipping_address',
                  'created_at', 'order_total', 'order_items']
        
class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only= True)

    class Meta:
        model = Review
        fields = ['id', 'user', 'rating', 'comment', 'created_at']

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id','order','amount','status', 'payment_method',
                  'transaction_id', 'created_at']