"""
REST API Routes
Equivalent to: Spring @RestController classes
"""
from flask import Blueprint, request, jsonify, send_file, render_template
from app import db, socketio
from app.models import MenuItem, Order, RestaurantTable
from app.services import (
    place_order, update_order_status, get_kitchen_orders,
    get_all_orders, get_table_orders, calculate_table_bill
)
import qrcode
from io import BytesIO
import uuid


# Blueprint for main routes
main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return jsonify({
        'message': 'QR Food Ordering System API',
        'version': '1.0.0',
        'endpoints': {
            'menu': '/api/menu',
            'orders': '/api/orders',
            'qr': '/api/qr'
        }
    })


# ============================================
# MENU CONTROLLER
# Equivalent to: MenuController.java
# ============================================
menu_bp = Blueprint('menu', __name__)

@menu_bp.route('', methods=['GET'])
def get_all_menu_items():
    """GET /api/menu - Get all available menu items"""
    items = MenuItem.query.filter_by(is_available=True).all()
    return jsonify([item.to_dict() for item in items])


@menu_bp.route('/categories', methods=['GET'])
def get_menu_by_category():
    """GET /api/menu/categories - Get menu grouped by category"""
    items = MenuItem.query.filter_by(is_available=True).all()
    
    grouped = {}
    for item in items:
        if item.category not in grouped:
            grouped[item.category] = []
        grouped[item.category].append(item.to_dict())
    
    return jsonify(grouped)


@menu_bp.route('/<int:item_id>', methods=['GET'])
def get_menu_item(item_id):
    """GET /api/menu/{id} - Get single menu item"""
    item = MenuItem.query.get_or_404(item_id)
    return jsonify(item.to_dict())


@menu_bp.route('', methods=['POST'])
def add_menu_item():
    """POST /api/menu - Add new menu item"""
    data = request.get_json()
    
    item = MenuItem(
        name=data['name'],
        description=data.get('description', ''),
        price=data['price'],
        category=data['category'],
        image_url=data.get('imageUrl', ''),
        is_available=data.get('available', True)
    )
    
    db.session.add(item)
    db.session.commit()
    
    return jsonify(item.to_dict()), 201


@menu_bp.route('/<int:item_id>', methods=['PUT'])
def update_menu_item(item_id):
    """PUT /api/menu/{id} - Update menu item"""
    item = MenuItem.query.get_or_404(item_id)
    data = request.get_json()
    
    item.name = data.get('name', item.name)
    item.description = data.get('description', item.description)
    item.price = data.get('price', item.price)
    item.category = data.get('category', item.category)
    item.image_url = data.get('imageUrl', item.image_url)
    item.is_available = data.get('available', item.is_available)
    
    db.session.commit()
    
    return jsonify(item.to_dict())


@menu_bp.route('/<int:item_id>', methods=['DELETE'])
def delete_menu_item(item_id):
    """DELETE /api/menu/{id} - Delete menu item"""
    item = MenuItem.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    
    return '', 204


@menu_bp.route('/<int:item_id>/toggle', methods=['PATCH'])
def toggle_availability(item_id):
    """PATCH /api/menu/{id}/toggle - Toggle availability"""
    item = MenuItem.query.get_or_404(item_id)
    item.is_available = not item.is_available
    db.session.commit()
    
    return jsonify(item.to_dict())


# ============================================
# ORDER CONTROLLER
# Equivalent to: OrderController.java
# ============================================
order_bp = Blueprint('order', __name__)

@order_bp.route('/place', methods=['POST'])
def place_new_order():
    """POST /api/orders/place - Customer places order"""
    data = request.get_json()
    
    try:
        order = place_order(
            table_number=data['tableNumber'],
            customer_name=data.get('customerName', 'Guest'),
            cart_items=data['items'],
            special_instructions=data.get('specialInstructions', '')
        )
        
        return jsonify(order.to_dict()), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@order_bp.route('/kitchen', methods=['GET'])
def get_kitchen_order_list():
    """GET /api/orders/kitchen - Active orders for kitchen"""
    orders = get_kitchen_orders()
    return jsonify([order.to_dict() for order in orders])


@order_bp.route('/all', methods=['GET'])
def get_all_order_list():
    """GET /api/orders/all - All orders for manager"""
    orders = get_all_orders()
    return jsonify([order.to_dict() for order in orders])


@order_bp.route('/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """GET /api/orders/{id} - Get single order"""
    order = Order.query.get_or_404(order_id)
    return jsonify(order.to_dict())


@order_bp.route('/table/<int:table_number>', methods=['GET'])
def get_orders_by_table(table_number):
    """GET /api/orders/table/{n} - All orders for a table"""
    orders = get_table_orders(table_number)
    return jsonify([order.to_dict() for order in orders])


@order_bp.route('/table/<int:table_number>/bill', methods=['GET'])
def get_bill(table_number):
    """GET /api/orders/table/{n}/bill - Calculate table bill"""
    total_bill = calculate_table_bill(table_number)
    orders = get_table_orders(table_number)
    
    return jsonify({
        'tableNumber': table_number,
        'totalBill': float(total_bill),
        'orders': [order.to_dict() for order in orders]
    })


@order_bp.route('/<int:order_id>/status', methods=['PATCH'])
def update_status(order_id):
    """PATCH /api/orders/{id}/status - Update order status"""
    data = request.get_json()
    
    try:
        order = update_order_status(order_id, data['status'])
        return jsonify(order.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 400


# ============================================
# QR CODE CONTROLLER
# Equivalent to: QRCodeController.java
# ============================================
qr_bp = Blueprint('qr', __name__)

@qr_bp.route('/table/<int:table_number>', methods=['GET'])
def generate_qr_code(table_number):
    """GET /api/qr/table/{n} - Generate QR code image"""
    from flask import current_app
    
    # Get or create table
    table = RestaurantTable.query.filter_by(table_number=table_number).first()
    if not table:
        table = RestaurantTable(table_number=table_number)
        db.session.add(table)
        db.session.commit()
    
    # Build QR URL with unique token
    base_url = current_app.config['BASE_URL']
    qr_url = f"{base_url}/customer.html?table={table_number}&token={table.qr_token}"
    
    # Update table's QR URL
    table.qr_code_url = qr_url
    db.session.commit()
    
    # Generate QR code image
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(qr_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to bytes
    img_io = BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)
    
    return send_file(img_io, mimetype='image/png')


@qr_bp.route('/tables', methods=['GET'])
def get_all_tables():
    """GET /api/qr/tables - List all tables"""
    tables = RestaurantTable.query.all()
    return jsonify([table.to_dict() for table in tables])


@qr_bp.route('/setup-tables', methods=['POST'])
def setup_tables():
    """POST /api/qr/setup-tables - Create tables in DB"""
    data = request.get_json()
    count = data.get('count', 10)
    
    for i in range(1, count + 1):
        if not RestaurantTable.query.filter_by(table_number=i).first():
            table = RestaurantTable(table_number=i)
            db.session.add(table)
    
    db.session.commit()
    tables = RestaurantTable.query.all()
    return jsonify([table.to_dict() for table in tables])


@qr_bp.route('/regenerate/<int:table_number>', methods=['POST'])
def regenerate_qr(table_number):
    """POST /api/qr/regenerate/{n} - Regenerate QR token"""
    from flask import current_app
    
    table = RestaurantTable.query.filter_by(table_number=table_number).first_or_404()
    
    # Generate new token
    new_token = str(uuid.uuid4())
    table.qr_token = new_token
    
    base_url = current_app.config['BASE_URL']
    new_url = f"{base_url}/customer.html?table={table_number}&token={new_token}"
    table.qr_code_url = new_url
    
    db.session.commit()
    
    return jsonify({
        'tableNumber': table_number,
        'newToken': new_token,
        'newQrUrl': new_url,
        'message': f'QR regenerated. Print new QR from /api/qr/table/{table_number}'
    })


# ============================================
# WEBSOCKET EVENTS
# Equivalent to: WebSocketConfig.java
# ============================================
from flask_socketio import join_room, leave_room

@socketio.on('connect')
def handle_connect():
    print('Client connected')


@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')


@socketio.on('join')
def handle_join(data):
    """Client joins a room (kitchen, manager, or table_{n})"""
    room = data.get('room')
    if room:
        join_room(room)
        print(f'Client joined room: {room}')


@socketio.on('leave')
def handle_leave(data):
    """Client leaves a room"""
    room = data.get('room')
    if room:
        leave_room(room)
        print(f'Client left room: {room}')
