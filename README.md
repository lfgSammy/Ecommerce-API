# E-commerce API

A fully featured e-commerce REST API built with Django and Django REST Framework.

## Features
- Token based authentication
- Product management with admin permissions
- Shopping cart with real-time totals
- Order placement with frozen prices at purchase time
- Automatic stock management
- Order cancellation without data loss
- Product reviews restricted to verified buyers

## Tech Stack
- Python
- Django
- Django REST Framework
- SQLite

## Setup
```bash
git clone https://github.com/lfgSammy/Ecommerce-API.git
cd Ecommerce-API
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## API Endpoints

### Auth
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | /api/auth/register/ | Register new user | No |
| POST | /api/auth/login/ | Login and get token | No |

### Products
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | /api/products/ | Get all products | No |
| POST | /api/products/ | Create a product | Admin only |
| GET | /api/products/{id}/ | Get single product | No |
| PUT | /api/products/{id}/ | Update product | Admin only |
| DELETE | /api/products/{id}/ | Delete product | Admin only |

### Cart
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | /api/cart/ | Get your cart | Yes |
| POST | /api/cart/ | Add item to cart | Yes |
| PUT | /api/cart/items/{id}/ | Update item quantity | Yes |
| DELETE | /api/cart/items/{id}/ | Remove item from cart | Yes |

### Orders
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | /api/orders/ | Get orders (admin sees all) | Yes |
| POST | /api/orders/ | Place an order | Yes |
| GET | /api/orders/{id}/ | Get single order | Owner or Admin |
| PATCH | /api/orders/{id}/ | Cancel order | Owner or Admin |

### Reviews
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | /api/products/{id}/reviews/ | Get product reviews | No |
| POST | /api/products/{id}/reviews/ | Review a product | Must have ordered |

## Key Design Decisions
- Prices are frozen at purchase time on OrderItems — price changes never affect past orders
- Orders are never deleted — they are cancelled to preserve financial records
- Stock reduces automatically when an order is placed
- Reviews are restricted to customers who have received the product
- Cart is created automatically on first interaction — no manual cart creation needed
