"""
Service Layer - Business Logic
Equivalent to: com.qrfood.service.OrderService.java
"""
from decimal import Decimal
from app import db, socketio
from app.models import MenuItem, Order, OrderItem, RestaurantTable
from flask_socketio import emit


def seed_data():
    """
    Seed initial data into database
    Equivalent to: DataLoader.java
    """
    # Check if data already exists
    if MenuItem.query.first() is not None:
        print("ℹ️  Data already seeded, skipping...")
        return
    
    # Seed menu items
    menu_items = [
        # STARTERS
        MenuItem(name='Veg Spring Rolls', description='Crispy rolls filled with mixed vegetables and herbs', 
                price=Decimal('120.00'), category='STARTER'),
        MenuItem(name='Chicken Tikka', description='Tender chicken marinated in spices, grilled to perfection', 
                price=Decimal('220.00'), category='STARTER'),
        MenuItem(name='Paneer Tikka', description='Cottage cheese cubes marinated and grilled', 
                price=Decimal('180.00'), category='STARTER'),
        MenuItem(name='Onion Rings', description='Golden crispy onion rings with dipping sauce', 
                price=Decimal('100.00'), category='STARTER'),
        
        # MAINS
        MenuItem(name='Butter Chicken', description='Classic creamy tomato-based chicken curry', 
                price=Decimal('320.00'), category='MAIN'),
        MenuItem(name='Dal Makhani', description='Slow-cooked black lentils with butter and cream', 
                price=Decimal('240.00'), category='MAIN'),
        MenuItem(name='Palak Paneer', description='Fresh cottage cheese in smooth spinach gravy', 
                price=Decimal('260.00'), category='MAIN'),
        MenuItem(name='Veg Biryani', description='Fragrant basmati rice cooked with seasonal vegetables', 
                price=Decimal('280.00'), category='MAIN'),
        MenuItem(name='Chicken Biryani', description='Aromatic rice dish cooked with tender chicken pieces', 
                price=Decimal('350.00'), category='MAIN'),
        MenuItem(name='Naan Bread', description='Freshly baked leavened flatbread (2 pcs)', 
                price=Decimal('60.00'), category='MAIN'),
        
        # DESSERTS
        MenuItem(name='Gulab Jamun', description='Soft milk-solid balls soaked in rose syrup (3 pcs)', 
                price=Decimal('90.00'), category='DESSERT'),
        MenuItem(name='Mango Kulfi', description='Traditional Indian ice cream with fresh mango', 
                price=Decimal('110.00'), category='DESSERT'),
        MenuItem(name='Chocolate Brownie', description='Warm fudgy brownie with vanilla ice cream', 
                price=Decimal('150.00'), category='DESSERT'),
        
        # DRINKS
        MenuItem(name='Mango Lassi', description='Thick yogurt-based mango drink', 
                price=Decimal('80.00'), category='DRINK'),
        MenuItem(name='Fresh Lime Soda', description='Refreshing lime with soda, sweet or salted', 
                price=Decimal('60.00'), category='DRINK'),
        MenuItem(name='Masala Chai', description='Indian spiced tea with milk', 
                price=Decimal('40.00'), category='DRINK'),
        MenuItem(name='Cold Coffee', description='Chilled coffee blended with milk and sugar', 
                price=Decimal('90.00'), category='DRINK'),
    ]
    
    for item in menu_items:
        db.session.add(item)
    
    # Seed restaurant tables
    for i in range(1, 11):
        table = RestaurantTable(table_number=i)
        db.session.add(table)
    
    db.session.commit()
    print("✅ Seeded 17 menu items and 10 tables into PostgreSQL")


def place_order(table_number, customer_name, cart_items, special_instructions):
    """
    Place a new order
    Equivalent to: OrderService.placeOrder()
    
    Args:
        table_number: int
        customer_name: str
        cart_items: list of {menuItemId, quantity, note}
        special_instructions: str
    
    Returns:
        Order object
    """
    order = Order(
        table_number=table_number,
        customer_name=customer_name,
        special_instructions=special_instructions,
        status='PENDING'
    )
    
    total = Decimal('0')
    
    for cart_item in cart_items:
        menu_item = MenuItem.query.get(cart_item['menuItemId'])
        if not menu_item:
            raise ValueError(f"Menu item {cart_item['menuItemId']} not found")
        
        quantity = cart_item['quantity']
        subtotal = menu_item.price * quantity
        
        order_item = OrderItem(
            menu_item=menu_item,
            quantity=quantity,
            item_price=menu_item.price,
            subtotal=subtotal,
            special_note=cart_item.get('note', '')
        )
        order.items.append(order_item)
        total += subtotal
    
    order.total_amount = total
    db.session.add(order)
    db.session.commit()
    
    # Broadcast to kitchen and manager via WebSocket
    order_dict = order.to_dict()
    socketio.emit('new_order', order_dict, namespace='/', room='kitchen')
    socketio.emit('new_order', order_dict, namespace='/', room='manager')
    
    return order


def update_order_status(order_id, new_status):
    """
    Update order status
    Equivalent to: OrderService.updateStatus()
    
    Args:
        order_id: int
        new_status: str (PENDING, CONFIRMED, PREPARING, READY, SERVED, CANCELLED, PAID)
    
    Returns:
        Order object
    """
    order = Order.query.get_or_404(order_id)
    order.status = new_status
    db.session.commit()
    
    # Broadcast updates via WebSocket
    order_dict = order.to_dict()
    socketio.emit('order_update', order_dict, namespace='/', room='kitchen')
    socketio.emit('order_update', order_dict, namespace='/', room='manager')
    socketio.emit('order_update', order_dict, namespace='/', room=f'table_{order.table_number}')
    
    return order


def get_kitchen_orders():
    """
    Get active kitchen orders (PENDING, CONFIRMED, PREPARING)
    Equivalent to: OrderService.getKitchenOrders()
    """
    return Order.query.filter(
        Order.status.in_(['PENDING', 'CONFIRMED', 'PREPARING'])
    ).order_by(Order.order_time.asc()).all()


def get_all_orders():
    """
    Get all orders sorted newest first
    Equivalent to: OrderService.getAllOrders()
    """
    return Order.query.order_by(Order.order_time.desc()).all()


def get_table_orders(table_number):
    """
    Get all orders for a specific table
    Equivalent to: OrderService.getTableOrders()
    """
    return Order.query.filter_by(table_number=table_number)\
        .order_by(Order.order_time.desc()).all()


def calculate_table_bill(table_number):
    """
    Calculate total unpaid bill for a table
    Equivalent to: OrderRepository.calculateTableBill()
    """
    result = db.session.query(db.func.sum(Order.total_amount))\
        .filter(Order.table_number == table_number)\
        .filter(~Order.status.in_(['CANCELLED', 'PAID']))\
        .scalar()
    
    return result if result else Decimal('0')
