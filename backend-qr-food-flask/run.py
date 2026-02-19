"""
QR Food Ordering System - Flask Backend
Main entry point

Run with: python run.py
Equivalent to: QRFoodOrderingApplication.main()
"""
import os
from app import create_app, socketio

# Get config from environment variable or use default
config_name = os.getenv('FLASK_ENV', 'development')
app = create_app(config_name)

if __name__ == '__main__':
    print("""
    ═══════════════════════════════════════════════════════════
    🍽  QR Food Ordering System - Flask Backend
    ═══════════════════════════════════════════════════════════
    
    🐍 Python 3.11+ | Flask 3.0.0 | PostgreSQL
    
    📡 Server running on: http://localhost:5000
    
    📋 API Endpoints:
       • Menu:   http://localhost:5000/api/menu
       • Orders: http://localhost:5000/api/orders
       • QR:     http://localhost:5000/api/qr
    
    📱 Access URLs:
       • Customer: http://localhost:5000/customer.html?table=1
       • Kitchen:  http://localhost:5000/kitchen.html
       • Manager:  http://localhost:5000/manager.html
    
    ⚡ WebSocket: Enabled for real-time updates
    💾 Database: PostgreSQL (qrfooddb)
    
    Press CTRL+C to stop
    ═══════════════════════════════════════════════════════════
    """)
    
    # Run with SocketIO support
    socketio.run(app, 
                debug=True, 
                host='0.0.0.0', 
                port=5000,
                allow_unsafe_werkzeug=True)
