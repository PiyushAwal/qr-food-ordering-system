"""
Database models for QR Food Ordering System
Equivalent to Java JPA Entities
"""
from datetime import datetime
from decimal import Decimal
import uuid
from app import db


class MenuItem(db.Model):
    """
    Menu Item Model
    Equivalent to: com.qrfood.model.MenuItem.java
    """
    __tablename__ = 'menu_items'
    
    id = db.Column(db.BigInteger, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(500))
    price = db.Column(db.Numeric(10, 2), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # STARTER, MAIN, DESSERT, DRINK
    image_url = db.Column(db.String(500))
    is_available = db.Column(db.Boolean, default=True, nullable=False)
    
    # Relationship to order items
    order_items = db.relationship('OrderItem', back_populates='menu_item', lazy=True)
    
    def __repr__(self):
        return f'<MenuItem {self.name} - ₹{self.price}>'
    
    def to_dict(self):
        """Convert to dictionary for JSON response"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': float(self.price),
            'category': self.category,
            'imageUrl': self.image_url,
            'available': self.is_available
        }


class RestaurantTable(db.Model):
    """
    Restaurant Table Model
    Equivalent to: com.qrfood.model.RestaurantTable.java
    """
    __tablename__ = 'restaurant_tables'
    
    id = db.Column(db.BigInteger, primary_key=True)
    table_number = db.Column(db.Integer, unique=True, nullable=False)
    qr_code_url = db.Column(db.String(500))
    qr_token = db.Column(db.String(100), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    is_occupied = db.Column(db.Boolean, default=False, nullable=False)
    
    def __repr__(self):
        return f'<Table {self.table_number}>'
    
    def to_dict(self):
        """Convert to dictionary for JSON response"""
        return {
            'id': self.id,
            'tableNumber': self.table_number,
            'qrCodeUrl': self.qr_code_url,
            'qrToken': self.qr_token,
            'occupied': self.is_occupied
        }


class Order(db.Model):
    """
    Order Model
    Equivalent to: com.qrfood.model.Order.java
    """
    __tablename__ = 'orders'
    
    id = db.Column(db.BigInteger, primary_key=True)
    table_number = db.Column(db.Integer, nullable=False, index=True)
    customer_name = db.Column(db.String(200))
    status = db.Column(db.String(30), default='PENDING', nullable=False, index=True)
    total_amount = db.Column(db.Numeric(10, 2))
    order_time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    special_instructions = db.Column(db.String(500))
    
    # Relationship to order items
    items = db.relationship('OrderItem', back_populates='order', cascade='all, delete-orphan', lazy='joined')
    
    def __repr__(self):
        return f'<Order {self.id} - Table {self.table_number} - {self.status}>'
    
    def to_dict(self):
        """Convert to dictionary for JSON response"""
        return {
            'id': self.id,
            'tableNumber': self.table_number,
            'customerName': self.customer_name,
            'status': self.status,
            'totalAmount': float(self.total_amount) if self.total_amount else 0,
            'orderTime': self.order_time.isoformat(),
            'specialInstructions': self.special_instructions,
            'items': [item.to_dict() for item in self.items]
        }


class OrderItem(db.Model):
    """
    Order Item Model (line items within an order)
    Equivalent to: com.qrfood.model.OrderItem.java
    """
    __tablename__ = 'order_items'
    
    id = db.Column(db.BigInteger, primary_key=True)
    order_id = db.Column(db.BigInteger, db.ForeignKey('orders.id', ondelete='CASCADE'), nullable=False, index=True)
    menu_item_id = db.Column(db.BigInteger, db.ForeignKey('menu_items.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    item_price = db.Column(db.Numeric(10, 2), nullable=False)  # Price snapshot at order time
    subtotal = db.Column(db.Numeric(10, 2), nullable=False)
    special_note = db.Column(db.String(300))
    
    # Relationships
    order = db.relationship('Order', back_populates='items')
    menu_item = db.relationship('MenuItem', back_populates='order_items')
    
    def __repr__(self):
        return f'<OrderItem {self.id} - Qty:{self.quantity}>'
    
    def to_dict(self):
        """Convert to dictionary for JSON response"""
        return {
            'id': self.id,
            'orderId': self.order_id,
            'menuItem': self.menu_item.to_dict() if self.menu_item else None,
            'quantity': self.quantity,
            'itemPrice': float(self.item_price),
            'subtotal': float(self.subtotal),
            'specialNote': self.special_note
        }
