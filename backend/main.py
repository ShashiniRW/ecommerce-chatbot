from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
import os
from dotenv import load_dotenv
from sqlalchemy.orm import Session
import uuid
import hashlib

# Import database and models
from database import engine, Base, SessionLocal, get_db
from models import Order, Product, Customer
from ai.chatbot import ChatbotService

# Load environment variables
load_dotenv()

# Create tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI
app = FastAPI(title="E-commerce Full Stack API", version="3.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize chatbot service
chatbot_service = ChatbotService()

# ============ Pydantic Models ============
class ProductCreate(BaseModel):
    name: str
    description: str
    price: float
    category: str
    stock: int
    image: Optional[str] = None
    rating: Optional[float] = 4.5

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category: Optional[str] = None
    stock: Optional[int] = None
    image: Optional[str] = None
    rating: Optional[float] = None

class ProductResponse(BaseModel):
    product_id: str
    name: str
    description: str
    price: float
    category: str
    stock: int
    image: Optional[str] = None
    rating: float
    
    class Config:
        from_attributes = True

class CustomerCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class CustomerLogin(BaseModel):
    email: EmailStr
    password: str

class CustomerResponse(BaseModel):
    customer_id: str
    name: str
    email: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    customer_id: str
    total_amount: float
    status: str = "pending"
    items: Optional[List[dict]] = []

class OrderResponse(BaseModel):
    order_id: str
    customer_id: str
    status: str
    total_amount: float
    items: Optional[List[dict]] = []
    created_at: datetime
    
    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[dict]] = []

class ChatResponse(BaseModel):
    response: str
    intent: str

# ============ Helper Functions ============
def hash_password(password: str) -> str:
    """Simple password hashing (use bcrypt in production)"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password"""
    return hash_password(plain_password) == hashed_password

# ============ Authentication Endpoints ============
@app.post("/api/auth/login", response_model=CustomerResponse)
def login(credentials: CustomerLogin, db: Session = Depends(get_db)):
    """Login endpoint"""
    customer = db.query(Customer).filter(Customer.email == credentials.email).first()
    
    if not customer or not verify_password(credentials.password, customer.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    return customer

@app.post("/api/auth/register", response_model=CustomerResponse)
def register(customer_data: CustomerCreate, db: Session = Depends(get_db)):
    """Register new customer"""
    # Check if email already exists
    existing = db.query(Customer).filter(Customer.email == customer_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    customer_id = f"C{str(uuid.uuid4())[:8].upper()}"
    
    new_customer = Customer(
        customer_id=customer_id,
        name=customer_data.name,
        email=customer_data.email,
        password=hash_password(customer_data.password)
    )
    
    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)
    
    return new_customer

# ============ Product Endpoints ============
@app.get("/")
def read_root():
    return {"message": "E-commerce Full Stack API v3.0", "status": "running"}

@app.get("/api/products", response_model=List[ProductResponse])
def get_all_products(db: Session = Depends(get_db)):
    """Get all products"""
    products = db.query(Product).all()
    return products

@app.get("/api/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: str, db: Session = Depends(get_db)):
    """Get a single product by ID"""
    product = db.query(Product).filter(Product.product_id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.post("/api/products", response_model=ProductResponse)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    """Create a new product"""
    product_id = f"P{str(uuid.uuid4())[:8].upper()}"
    
    new_product = Product(
        product_id=product_id,
        name=product.name,
        description=product.description,
        price=product.price,
        category=product.category,
        stock=product.stock,
        image=product.image,
        rating=product.rating
    )
    
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    
    # Sync to Qdrant for chatbot search
    try:
        chatbot_service._sync_products_to_qdrant()
    except Exception as e:
        print(f"Warning: Could not sync to Qdrant: {e}")
    
    return new_product

@app.put("/api/products/{product_id}", response_model=ProductResponse)
def update_product(product_id: str, product_update: ProductUpdate, db: Session = Depends(get_db)):
    """Update an existing product"""
    product = db.query(Product).filter(Product.product_id == product_id).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Update fields if provided
    if product_update.name is not None:
        product.name = product_update.name
    if product_update.description is not None:
        product.description = product_update.description
    if product_update.price is not None:
        product.price = product_update.price
    if product_update.category is not None:
        product.category = product_update.category
    if product_update.stock is not None:
        product.stock = product_update.stock
    if product_update.image is not None:
        product.image = product_update.image
    if product_update.rating is not None:
        product.rating = product_update.rating
    
    db.commit()
    db.refresh(product)
    
    # Sync to Qdrant
    try:
        chatbot_service._sync_products_to_qdrant()
    except Exception as e:
        print(f"Warning: Could not sync to Qdrant: {e}")
    
    return product

@app.delete("/api/products/{product_id}")
def delete_product(product_id: str, db: Session = Depends(get_db)):
    """Delete a product"""
    product = db.query(Product).filter(Product.product_id == product_id).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(product)
    db.commit()
    
    # Sync to Qdrant
    try:
        chatbot_service._sync_products_to_qdrant()
    except Exception as e:
        print(f"Warning: Could not sync to Qdrant: {e}")
    
    return {"message": "Product deleted successfully"}

# ============ Customer Endpoints ============
@app.get("/api/customers", response_model=List[CustomerResponse])
def get_all_customers(db: Session = Depends(get_db)):
    """Get all customers"""
    customers = db.query(Customer).all()
    return customers

@app.post("/api/customers", response_model=CustomerResponse)
def create_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    """Create a new customer (same as register)"""
    return register(customer, db)

# ============ Order Endpoints ============
@app.get("/api/orders", response_model=List[OrderResponse])
def get_all_orders(customer_id: Optional[str] = None, db: Session = Depends(get_db)):
    """Get all orders, optionally filtered by customer"""
    query = db.query(Order)
    if customer_id:
        query = query.filter(Order.customer_id == customer_id)
    orders = query.all()
    return orders

@app.get("/api/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: str, db: Session = Depends(get_db)):
    """Get order by ID"""
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.post("/api/orders", response_model=OrderResponse)
def create_order(order: OrderCreate, db: Session = Depends(get_db)):
    """Create a new order"""
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.customer_id == order.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    order_id = f"ORD{str(uuid.uuid4())[:8].upper()}"
    
    new_order = Order(
        order_id=order_id,
        customer_id=order.customer_id,
        status=order.status,
        total_amount=order.total_amount,
        items=order.items
    )
    
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    
    return new_order

@app.put("/api/orders/{order_id}/status")
def update_order_status(order_id: str, status: str, db: Session = Depends(get_db)):
    """Update order status"""
    order = db.query(Order).filter(Order.order_id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    valid_statuses = ["pending", "processing", "shipped", "delivered", "cancelled"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    order.status = status
    db.commit()
    db.refresh(order)
    
    return {"message": "Order status updated", "order_id": order_id, "status": status}

# ============ Chatbot Endpoints ============
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process chatbot message"""
    try:
        response, intent = await chatbot_service.process_message(
            request.message, 
            request.conversation_history
        )
        return ChatResponse(response=response, intent=intent)
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/products/search")
async def search_products(query: str, limit: int = 5):
    """Search products using vector similarity"""
    try:
        products = await chatbot_service.search_products(query, limit)
        return {"products": products}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ System Endpoints ============
@app.get("/health")
def health_check():
    return {
        "status": "healthy", 
        "qdrant": "connected", 
        "database": "connected",
        "version": "3.0"
    }

@app.post("/api/sync-vector-store")
async def sync_vector_store():
    """Manually trigger vector store sync"""
    try:
        chatbot_service._sync_products_to_qdrant()
        return {"message": "Vector store synced successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)