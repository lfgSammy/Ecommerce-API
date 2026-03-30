from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Product,Cart,CartItem,Order,OrderItem, Review
from .serializers import (ProductSerializer, CartSerializer, CartItemSerializer,
                          OrderSerializer,OrderItemSerializer,ReviewSerializer)
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status
from django.contrib.auth import authenticate
from users.models import User
from rest_framework.authtoken.models import Token
from django.db import transaction


class LoginView(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username = username, password = password)
        if user:
            token, created = Token.objects.get_or_create(user= user)
            return Response({'token': token.key})
        return Response({'error':'Invalid Credentials'}, status=status.HTTP_401_UNAUTHORIZED)

class RegisterView(APIView):
    def post(self, request):
        username = request.data.get('username')
        email = request.data.get('email')
        password = request.data.get('password')
        if not username or not email or not password:
            return Response({'error': 'All fields are required'}, status=status.HTTP_400_BAD_REQUEST)
        if User.objects.filter(username= username).exists():
            return Response({'error':'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)
        user = User.objects.create_user(username=username, email=email, password=password)
        token, created = Token.objects.get_or_create(user= user)
        return Response({'token':token.key}, status=status.HTTP_201_CREATED)

class ProductListView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated()]
   
    def get(self, request):
        products = Product.objects.all()
        serializer = ProductSerializer(products, many= True)
        return Response(serializer.data)
   
    def post(self, request):
        if not request.user.is_staff:
            return Response({"error":"Only admin can add products"}, status=status.HTTP_403_FORBIDDEN)
        serializer = ProductSerializer(data= request.data)
        if serializer.is_valid():
            serializer.save(created_by = request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
class ProductDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return[AllowAny()]
        return[IsAuthenticated()]
    def get_object(self, pk):
        try:
            return Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            return None
    def get(self, request, pk):
        product = self.get_object(pk)
        if not product:
            return Response({'error':'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProductSerializer(product)
        return Response(serializer.data)
    def put(self, request, pk):
        product = self.get_object(pk)
        if not product:
            return Response({'error':'Product not found'}, status= status.HTTP_404_NOT_FOUND)
        if not request.user.is_staff:
            return Response({'error':'Admins only'}, status= status.HTTP_403_FORBIDDEN)
        serializer = ProductSerializer(product, data= request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    def delete(self, request, pk):
        product = self.get_object(pk)
        if not product:
            return Response({'error':'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        if not request.user.is_staff:
            return Response({'error':'You are not allowed to delete this post'},
                            status=status.HTTP_403_FORBIDDEN)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
class CartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    def post(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity') or 1)

        # check if product exists
        product = Product.objects.filter(id=product_id).first()
        if not product:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        # check if product is active
        if product.status != 'active':
            return Response({'error': 'Product is not available'}, status=status.HTTP_400_BAD_REQUEST)

        # check if enough stock
        if product.stock < quantity:
            return Response({'error': 'Not enough stock available'}, status=status.HTTP_400_BAD_REQUEST)

        # check if item already exists in cart
        cart_item = CartItem.objects.filter(cart=cart, product=product).first()
        if cart_item:
            # item exists - increase quantity
            cart_item.quantity += quantity
            cart_item.save()
        else:
            # item doesn't exist - create new cart item
            CartItem.objects.create(cart=cart, product=product, quantity=quantity)

        serializer = CartSerializer(cart)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
class CartItemView(APIView):
    permission_classes = [IsAuthenticated]
    def put(self, request, item_id):
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart_item = CartItem.objects.filter(id=item_id, cart= cart).first()
        if not cart_item:
            return Response({'error':'Items not found in cart'}, status=status.HTTP_404_NOT_FOUND)
        quantity = int(request.data.get('quantity'))
        if not quantity or quantity < 1:
            return Response({'error': 'Quantity must be at least 1'},
                            status=status.HTTP_400_BAD_REQUEST)
        if cart_item.product.stock < quantity:
            return Response({'error':'Not enough stock'}, status=status.HTTP_400_BAD_REQUEST)
        cart_item.quantity = quantity
        cart_item.save()

        serializer = CartSerializer(cart)
        return Response(serializer.data)
    def delete(self, request, item_id):
        cart, created = Cart.objects.get_or_create(user= request.user)
        cart_item = CartItem.objects.filter(id=item_id, cart= cart).first()
        if not cart_item:
            return Response({'error':'item not found in cart'},
                            status=status.HTTP_404_NOT_FOUND)
        cart_item.delete()
        serializer = CartSerializer(cart)
        return Response(serializer.data)
    
class OrderView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        if request.user.is_staff:
            orders = Order.objects.all()
        else:
            orders = Order.objects.filter(user= request.user)
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)
    def post(self, request):
        cart = Cart.objects.filter(user=request.user).first()
        if not cart or not cart.items.exists():
            return Response({'error':'Your cart is empty'}, status=status.HTTP_400_BAD_REQUEST)
        
        shipping_address = request.data.get('shipping_address')
        if not shipping_address:
            return Response({'error':'Shipping address cannot be blank'},
                            status=status.HTTP_400_BAD_REQUEST)
        
        with transaction.atomic():
            order = Order.objects.create(
                user= request.user,
                shipping_address = shipping_address,
                total_price = cart.get_cart_total()
            )
            for item in cart.items.all():
                OrderItem.objects.create(
                    order= order,
                    product = item.product,
                    quantity = item.quantity,
                    price_at_purchase = item.product.price,
            )
                item.product.stock -= item.quantity
                item.product.save()

            cart.items.all().delete()
            serializer = OrderSerializer(order)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
    
class OrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return None
        if not request.user.is_staff and order.user != request.user:
            return None
        return order
        
    def get(self, request, order_id):
        order = self.get_object(request, order_id)
        if not order:
            return Response({'error':'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = OrderSerializer(order)
        return Response(serializer.data)
    
    def patch(self, request, order_id):
        order = self.get_object(request, order_id)
        if not order:
            return Response({'error':'Order not found'}, status= status.HTTP_404_NOT_FOUND)
        if order.status == 'delivered':
            return Response({'errors':'Cannot cancel a delivered order'},
                            status=status.HTTP_400_BAD_REQUEST)
        order.status = 'cancelled'
        order.save()
        serializer = OrderSerializer(order)
        return Response(serializer.data)

class ReviewView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated()]
    def get(self, request, pk):
        reviews = Review.objects.filter(product_id=pk)
        serializer = ReviewSerializer(reviews, many= True)
        return Response(serializer.data)

    def post(self, request, pk):
        product = Product.objects.filter(id= pk).first()
        if not product:
            return Response({'error':'Product not found'},
                            status=status.HTTP_404_NOT_FOUND)
        has_ordered = OrderItem.objects.filter(
            order__user = request.user,
            product= product,
            order__status = 'delivered'
        ).exists()
        if not has_ordered:
            return Response({'error':'You cannot review a product you did not order'},
                            status= status.HTTP_400_BAD_REQUEST)
        if Review.objects.filter(user= request.user, product= product).exists():
            return Response({'error':'You have already reviewed this product'},
                            status=status.HTTP_400_BAD_REQUEST
                            )
        rating = request.data.get('rating')
        if not rating or int(rating) < 1 or int(rating) > 5:
            return Response({'error':'Rating must be between 1 and 5'},
                            status=status.HTTP_400_BAD_REQUEST)
        
        review = Review.objects.create(
            user = request.user,
            product = product,
            rating = rating,
            comment = request.data.get('comment')
        )
        serializer = ReviewSerializer(review)
        return Response(serializer.data, status=status.HTTP_201_CREATED)