from django.db import models
from users.models import User

class Category(models.Model):
    name = models.CharField(max_length= 20)
    slug = models.SlugField(unique=True, blank= False)
    description = models.TextField(blank= True)

    def __str__(self):
        return self.name

class Product(models.Model):
    STATUS_CHOICES = [
        ('active', 'ACTIVE'),
        ('discontinued', 'Discontinued'),
    ]
    name = models.CharField(max_length= 30)
    description = models.TextField(blank= True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    stock = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/', blank=True, null= True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank= True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add= True)
    updated_at = models.DateTimeField(auto_now= True)

    def __str__(self):
        return self.name
    
class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add= True)
    updated_at = models.DateTimeField(auto_now= True)

    def __str__(self):
        return f"{self.user.username}'s cart"
    def get_cart_total(self):
        return sum(item.get_total() for item in self.items.all())
    
class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'product')

    def __str__(self):
        return f"{self.quantity} x {self.product}"
    
    def get_total(self):
        return self.product.price * self.quantity
    
class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'PENDING'),
        ('confirmed', 'CONFIRMED'),
        ('shipped', 'SHIPPED'),
        ('delivered', 'DELIVERED'),
        ('cancelled', 'CANCELLED'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name= 'orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_address = models.CharField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.id} by {self.user.username}"
    
    def get_order_total(self):
        return sum(item.get_total() for item in self.order_items.all())
    
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null= True, related_name='order_items')
    quantity = models.PositiveIntegerField()
    price_at_purchase = models.DecimalField(max_digits=10, decimal_places= 2)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"
    
    def get_total(self):
        return self.price_at_purchase * self.quantity
    
class Payment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'PENDING'),
        ('completed', 'COMPLETED'),
        ('failed', 'FAILED'),
        ('refunded', 'REFUNDED')
    ]
    PAYMENT_METHOD_CHOICES = [
        ('card', 'CARD'),
        ('bank_transfer', 'BANK_TRANSFER'),
        ('ussd', 'USSD')
    ]

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    transaction_id = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for Order{self.order.id}"
    
class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveIntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'product')
    def __str__(self):
        return f"{self.user.username} reviewed {self.product.name}"