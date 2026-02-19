"""
Flask Application Factory
Equivalent to: QRFoodOrderingApplication.java
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from flask_socketio import SocketIO
from config import config

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
socketio = SocketIO(cors_allowed_origins="*")


def create_app(config_name='development'):
    """
    Application factory pattern
    Creates and configures the Flask app
    """
    app = Flask(__name__, 
                static_folder='../static',
                template_folder='../templates')
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app)
    socketio.init_app(app)
    
    # Register blueprints (equivalent to Spring Controllers)
    from app.routes import menu_bp, order_bp, qr_bp, main_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(menu_bp, url_prefix='/api/menu')
    app.register_blueprint(order_bp, url_prefix='/api/orders')
    app.register_blueprint(qr_bp, url_prefix='/api/qr')
    
    # Create database tables
    with app.app_context():
        db.create_all()
        # Seed data on first run
        from app.services import seed_data
        seed_data()
    
    return app
