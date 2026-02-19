# 🐍 QR Food Ordering System - Flask Backend
### Python 3.11+ | Flask 3.0 | PostgreSQL | WebSocket

Complete Python Flask backend equivalent to your Java Spring Boot project.

---

## 📁 Project Structure

```
qrfood-flask/
├── run.py                  ← Entry point (python run.py)
├── config.py               ← Configuration (database, settings)
├── requirements.txt        ← Python dependencies
├── .env                    ← Environment variables
├── .gitignore
│
├── app/
│   ├── __init__.py        ← App factory
│   ├── models.py          ← Database models (JPA entities)
│   ├── routes.py          ← REST API controllers
│   └── services.py        ← Business logic layer
│
├── static/
│   ├── customer.html      ← Customer menu page
│   ├── kitchen.html       ← Kitchen display
│   └── manager.html       ← Manager dashboard
│
└── migrations/            ← Database migrations (auto-created)
```

---

## 🚀 Quick Start

### Step 1 — Install Python 3.11+

Check your Python version:
```bash
python --version
```

If not installed, download from: https://www.python.org/downloads/

---

### Step 2 — Create Virtual Environment

```bash
cd qrfood-flask
python -m venv venv
```

**Activate virtual environment:**

Windows:
```bash
venv\Scripts\activate
```

Linux/Mac:
```bash
source venv/bin/activate
```

---

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- Flask 3.0.0
- Flask-SQLAlchemy (ORM)
- Flask-SocketIO (WebSocket)
- psycopg2 (PostgreSQL driver)
- qrcode (QR generation)
- And more...

---

### Step 4 — Setup PostgreSQL Database

**Open pgAdmin or psql:**
```sql
CREATE DATABASE qrfooddb;
```

**Update `.env` file** with your password:
```
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/qrfooddb
```

---

### Step 5 — Run the Application

```bash
python run.py
```

You should see:
```
✅ Seeded 17 menu items and 10 tables into PostgreSQL
 * Running on http://0.0.0.0:5000
```

---

## 📡 API Endpoints (Same as Java Backend)

| Method | URL | Description |
|--------|-----|-------------|
| **Menu Management** |
| GET | `/api/menu` | Get all menu items |
| GET | `/api/menu/categories` | Items by category |
| POST | `/api/menu` | Add menu item |
| PUT | `/api/menu/{id}` | Update item |
| DELETE | `/api/menu/{id}` | Delete item |
| PATCH | `/api/menu/{id}/toggle` | Toggle availability |
| **Order Management** |
| POST | `/api/orders/place` | Place order |
| GET | `/api/orders/kitchen` | Kitchen orders |
| GET | `/api/orders/all` | All orders |
| GET | `/api/orders/{id}` | Single order |
| GET | `/api/orders/table/{n}` | Table orders |
| GET | `/api/orders/table/{n}/bill` | Table bill |
| PATCH | `/api/orders/{id}/status` | Update status |
| **QR Code Generation** |
| GET | `/api/qr/table/{n}` | QR image |
| GET | `/api/qr/tables` | All tables |
| POST | `/api/qr/setup-tables` | Create tables |
| POST | `/api/qr/regenerate/{n}` | Regenerate QR |

---

## 🌐 Access URLs

```
Customer Menu: http://localhost:5000/customer.html?table=1
Kitchen Screen: http://localhost:5000/kitchen.html
Manager Dashboard: http://localhost:5000/manager.html
QR Code: http://localhost:5000/api/qr/table/1
```

---

## 🔄 Java vs Flask Comparison

| Java Spring Boot | Flask Python | Purpose |
|------------------|--------------|---------|
| `QRFoodOrderingApplication.java` | `run.py` | Entry point |
| `application.properties` | `.env` + `config.py` | Configuration |
| `@Entity` classes | `db.Model` classes | Database models |
| `@Repository` interfaces | SQLAlchemy queries | Data access |
| `@Service` classes | `services.py` functions | Business logic |
| `@RestController` classes | Blueprint routes | REST API |
| `@Configuration` + `WebSocketConfig` | `socketio` in `__init__.py` | WebSocket |
| `CommandLineRunner` | `seed_data()` in services | Data seeding |
| Maven `pom.xml` | `requirements.txt` | Dependencies |
| Port 8080 | Port 5000 | Default port |

---

## ⚡ WebSocket Real-Time Updates

**Rooms (same as Java backend):**
- `kitchen` → Kitchen screen subscribes
- `manager` → Manager dashboard subscribes  
- `table_{n}` → Customer at table N subscribes

**Client-side connection (JavaScript):**
```javascript
const socket = io('http://localhost:5000');

// Join kitchen room
socket.emit('join', {room: 'kitchen'});

// Listen for new orders
socket.on('new_order', (order) => {
    console.log('New order:', order);
});

// Listen for status updates
socket.on('order_update', (order) => {
    console.log('Order updated:', order);
});
```

---

## 🗄️ Database Models

### MenuItem
```python
id, name, description, price, category, image_url, is_available
```

### RestaurantTable
```python
id, table_number, qr_code_url, qr_token, is_occupied
```

### Order
```python
id, table_number, customer_name, status, total_amount, 
order_time, special_instructions
```

### OrderItem
```python
id, order_id, menu_item_id, quantity, item_price, 
subtotal, special_note
```

---

## 🔧 Configuration Options

**Edit `.env` file:**

```bash
# Change port (default 5000)
FLASK_RUN_PORT=8080

# Change to your IP for multi-device access
BASE_URL=http://192.168.1.5:5000

# Production mode
FLASK_ENV=production

# Database
DATABASE_URL=postgresql://user:pass@host:port/dbname
```

---

## 📊 Database Migrations

**Initialize migrations** (first time only):
```bash
flask db init
```

**Create migration** (after changing models):
```bash
flask db migrate -m "description"
```

**Apply migration:**
```bash
flask db upgrade
```

---

## 🧪 Testing

**Run tests:**
```bash
pytest
```

**Test API with curl:**
```bash
# Get menu
curl http://localhost:5000/api/menu

# Place order
curl -X POST http://localhost:5000/api/orders/place \
  -H "Content-Type: application/json" \
  -d '{
    "tableNumber": 1,
    "customerName": "Test",
    "items": [{"menuItemId": 1, "quantity": 2, "note": ""}]
  }'
```

---

## 🚀 Deployment

### Option 1: Railway.app (Free)
1. Push to GitHub
2. Connect to Railway
3. Add PostgreSQL addon
4. Set environment variables
5. Deploy!

### Option 2: PythonAnywhere (Free tier)
1. Upload code
2. Create virtual environment
3. Install dependencies
4. Configure WSGI
5. Start app

### Option 3: Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "run.py"]
```

---

## 🔥 Hot Reload (Development)

Flask automatically reloads when you change code. No need to restart!

---

## 📝 Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_APP` | `run.py` | App entry point |
| `FLASK_ENV` | `development` | Environment |
| `DATABASE_URL` | `postgresql://...` | PostgreSQL connection |
| `BASE_URL` | `http://localhost:5000` | For QR codes |
| `SECRET_KEY` | `dev-secret-key...` | Flask sessions |

---

## 🐛 Troubleshooting

**Port 5000 already in use:**
```bash
# Change port in run.py:
socketio.run(app, port=8080)
```

**PostgreSQL connection error:**
```bash
# Check .env file has correct credentials
# Make sure PostgreSQL is running
```

**Dependencies not installing:**
```bash
# Upgrade pip first
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**WebSocket not working:**
```bash
# Make sure eventlet is installed
pip install eventlet
```

---

## 📚 Additional Resources

- Flask docs: https://flask.palletsprojects.com/
- Flask-SQLAlchemy: https://flask-sqlalchemy.palletsprojects.com/
- Flask-SocketIO: https://flask-socketio.readthedocs.io/
- PostgreSQL: https://www.postgresql.org/docs/

---

## ✅ What Works (100% Feature Parity with Java)

✅ All REST API endpoints
✅ PostgreSQL database integration
✅ Real-time WebSocket updates
✅ QR code generation with unique tokens
✅ Order status workflow
✅ Menu management
✅ Table billing
✅ Data seeding on startup
✅ CORS enabled
✅ Same frontend HTML files

---

## 🎓 For Your Teacher/Presentation

**This Flask backend:**
- Has 100% feature parity with Java Spring Boot version
- Uses industry-standard Flask framework
- Follows MVC architecture pattern
- Uses SQLAlchemy ORM (equivalent to Hibernate/JPA)
- Implements RESTful API design
- Real-time WebSocket communication
- Production-ready code structure
- Easy to understand and maintain

**Key Advantages of Flask:**
- ✅ Simpler syntax than Java
- ✅ Faster development time
- ✅ Less boilerplate code
- ✅ Large ecosystem of libraries
- ✅ Popular in startups and industry

---

**Your Flask backend is ready to run! 🚀**
