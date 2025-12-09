from database import SessionLocal, Base, engine
from models import Customer, Order, Product
from datetime import datetime, timedelta
import hashlib

# Password hashing function
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

# Create tables
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Sample customers (WITH PASSWORDS NOW!)
customers = [
    Customer(
        customer_id="C001", 
        email="john@example.com", 
        name="John Doe",
        password=hash_password("password123")  # ← ADD THIS
    ),
    Customer(
        customer_id="C002", 
        email="jane@example.com", 
        name="Jane Smith",
        password=hash_password("password123")  # ← ADD THIS
    ),
]

# Sample orders
orders = [
    Order(order_id="ORD001", customer_id="C001", status="delivered", total_amount=119.98, created_at=datetime.now() - timedelta(days=5)),
    Order(order_id="ORD002", customer_id="C001", status="shipped", total_amount=45.99, created_at=datetime.now() - timedelta(days=2)),
    Order(order_id="ORD003", customer_id="C002", status="pending", total_amount=89.99, created_at=datetime.now() - timedelta(days=1)),
]

# Sample products
products = [
    Product(product_id="P001", name="Wireless Mouse", description="Ergonomic wireless mouse with USB receiver", price=29.99, category="Electronics", stock=50),
    Product(product_id="P002", name="Mechanical Keyboard", description="RGB mechanical gaming keyboard with customizable keys", price=89.99, category="Electronics", stock=30),
    Product(product_id="P003", name="USB-C Hub", description="7-in-1 USB-C hub with HDMI and SD card reader", price=45.99, category="Electronics", stock=25),
    Product(product_id="P004", name="Laptop Stand", description="Aluminum laptop stand with adjustable height", price=39.99, category="Accessories", stock=40),
    Product(product_id="P005", name="Webcam HD", description="1080p HD webcam with built-in microphone", price=59.99, category="Electronics", stock=20),
    Product(product_id="P006", name="Wireless Headphones", description="Noise-cancelling Bluetooth headphones with 30-hour battery", price=149.99, category="Electronics", stock=15),
    Product(product_id="P007", name="Phone Stand", description="Adjustable phone holder for desk", price=19.99, category="Accessories", stock=60),
    Product(product_id="P008", name="Wireless Keyboard", description="Slim wireless keyboard with quiet keys", price=49.99, category="Electronics", stock=35),
    Product(product_id="P009", name="Wireless Earbuds", description="True wireless earbuds with charging case", price=79.99, category="Electronics", stock=25),
    Product(product_id="P010", name="Wireless Speaker", description="Portable Bluetooth speaker with 12-hour battery", price=39.99, category="Electronics", stock=30),
]

# Add all data
for customer in customers:
    db.merge(customer)

for order in orders:
    db.merge(order)

for product in products:
    db.merge(product)

db.commit()
db.close()

print("✅ Sample data added successfully!")
print("📦 Products added:", len(products))
print("👥 Customers added:", len(customers))
print("📋 Orders added:", len(orders))
print("\n🔐 Test Login Credentials:")
print("   Email: john@example.com")
print("   Password: password123")