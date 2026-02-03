"""
Live Location Tracker - Python Backend Server
Flask-based REST API for user authentication and location tracking
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import bcrypt
import jwt
import os
import time
import random
import string
from datetime import datetime, timedelta
from functools import wraps

app = Flask(__name__)
CORS(app)

# Configuration
PORT = int(os.environ.get('PORT', 3000))
JWT_SECRET = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
DB_PATH = os.path.join(os.path.dirname(__file__), 'database.sqlite')


# ==================== DATABASE SETUP ====================

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database tables"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Locations table - stores all location updates
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            timestamp INTEGER NOT NULL,
            accuracy REAL,
            speed REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Places table - stores visited places
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS places (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            arrival_time INTEGER NOT NULL,
            departure_time INTEGER,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Create indexes for faster queries
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_locations_user_timestamp 
        ON locations(user_id, timestamp)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_places_user 
        ON places(user_id)
    ''')
    
    conn.commit()
    conn.close()
    print("✓ Database initialized successfully")


# ==================== HELPER FUNCTIONS ====================

def generate_user_id():
    """Generate unique user ID"""
    random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=9))
    return f"user_{int(time.time())}_{random_str}"


def generate_token(user_id):
    """Generate JWT token"""
    payload = {
        'userId': user_id,
        'exp': datetime.utcnow() + timedelta(days=30)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm='HS256')


def verify_token(f):
    """Decorator to verify JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return jsonify({'success': False, 'message': 'No token provided'}), 401
        
        try:
            token = auth_header.split(' ')[1]
            payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
            request.user_id = payload['userId']
        except jwt.ExpiredSignatureError:
            return jsonify({'success': False, 'message': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'success': False, 'message': 'Invalid token'}), 401
        except Exception:
            return jsonify({'success': False, 'message': 'Invalid token'}), 401
        
        return f(*args, **kwargs)
    return decorated


# ==================== AUTHENTICATION ROUTES ====================

@app.route('/api/auth/signup', methods=['POST'])
def signup():
    """Create new user account"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({
                'success': False,
                'message': 'Email and password are required'
            }), 400
        
        conn = get_db()
        cursor = conn.cursor()
        
        # Check if user already exists
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            conn.close()
            return jsonify({
                'success': False,
                'message': 'User already exists'
            }), 400
        
        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        user_id = generate_user_id()
        
        # Insert user
        cursor.execute(
            'INSERT INTO users (id, email, password) VALUES (?, ?, ?)',
            (user_id, email, hashed_password.decode('utf-8'))
        )
        conn.commit()
        conn.close()
        
        token = generate_token(user_id)
        
        return jsonify({
            'success': True,
            'message': 'User created successfully',
            'token': token,
            'user': {
                'id': user_id,
                'email': email
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500


@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({
                'success': False,
                'message': 'Email and password are required'
            }), 400
        
        conn = get_db()
        cursor = conn.cursor()
        
        # Find user
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401
        
        # Verify password
        if not bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401
        
        token = generate_token(user['id'])
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user['id'],
                'email': user['email']
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500


# ==================== LOCATION ROUTES ====================

@app.route('/api/location/update', methods=['POST'])
@verify_token
def update_location():
    """Receive live location updates"""
    try:
        data = request.get_json()
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        timestamp = data.get('timestamp')
        accuracy = data.get('accuracy')
        speed = data.get('speed')
        user_id = request.user_id
        
        if latitude is None or longitude is None or timestamp is None:
            return jsonify({
                'success': False,
                'message': 'Latitude, longitude, and timestamp are required'
            }), 400
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO locations (user_id, latitude, longitude, timestamp, accuracy, speed)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, latitude, longitude, timestamp, accuracy, speed))
        
        location_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Location updated successfully',
            'locationId': location_id
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500


@app.route('/api/location/path/<user_id>', methods=['GET'])
@verify_token
def get_location_path(user_id):
    """Get location path (travel history)"""
    try:
        # Verify user can only access their own data
        if user_id != request.user_id:
            return jsonify({
                'success': False,
                'message': 'Access denied'
            }), 403
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT latitude, longitude, timestamp, accuracy, speed
            FROM locations
            WHERE user_id = ?
            ORDER BY timestamp ASC
        ''', (user_id,))
        
        locations = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return jsonify(locations)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500


@app.route('/api/location/places/<user_id>', methods=['GET'])
@verify_token
def get_places(user_id):
    """Get places visited"""
    try:
        if user_id != request.user_id:
            return jsonify({
                'success': False,
                'message': 'Access denied'
            }), 403
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM places 
            WHERE user_id = ? 
            ORDER BY arrival_time DESC
        ''', (user_id,))
        
        places = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return jsonify(places)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500


# ==================== ADMIN ROUTES ====================

@app.route('/api/admin/users', methods=['GET'])
def get_all_users():
    """Get all users (for admin dashboard)"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, email, created_at FROM users')
        users = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return jsonify({
            'success': True,
            'users': users
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500


@app.route('/api/admin/locations/<user_id>', methods=['GET'])
def get_user_locations(user_id):
    """Get all locations for a user (for admin dashboard)"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT latitude, longitude, timestamp, accuracy, speed, created_at
            FROM locations
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT 100
        ''', (user_id,))
        
        locations = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return jsonify({
            'success': True,
            'locations': locations
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500


@app.route('/api/admin/latest-locations', methods=['GET'])
def get_latest_locations():
    """Get latest location for all users (for admin dashboard map)"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT u.id, u.email, l.latitude, l.longitude, l.timestamp, l.accuracy, l.speed
            FROM users u
            LEFT JOIN locations l ON u.id = l.user_id
            WHERE l.id = (
                SELECT MAX(l2.id) FROM locations l2 WHERE l2.user_id = u.id
            )
        ''')
        
        locations = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return jsonify({
            'success': True,
            'locations': locations
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500


# ==================== HEALTH CHECK ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'message': 'Server is running',
        'timestamp': datetime.utcnow().isoformat()
    })


@app.route('/', methods=['GET'])
def home():
    """Home page"""
    return jsonify({
        'message': 'Live Location Tracker Backend API',
        'version': '1.0.0',
        'endpoints': {
            'health': '/api/health',
            'signup': 'POST /api/auth/signup',
            'login': 'POST /api/auth/login',
            'update_location': 'POST /api/location/update',
            'get_path': 'GET /api/location/path/<userId>',
            'get_places': 'GET /api/location/places/<userId>',
            'admin_users': 'GET /api/admin/users',
            'admin_locations': 'GET /api/admin/locations/<userId>',
            'admin_latest': 'GET /api/admin/latest-locations'
        }
    })


# ==================== MAIN ====================

if __name__ == '__main__':
    print("\n" + "="*50)
    print("   Live Location Tracker - Python Backend")
    print("="*50)
    
    # Initialize database
    init_db()
    
    print(f"\n🚀 Server starting on http://localhost:{PORT}")
    print(f"📍 Health check: http://localhost:{PORT}/api/health")
    print(f"\n📱 For Android Emulator use: http://10.0.2.2:{PORT}")
    print(f"📱 For Real Device use: http://YOUR_IP_ADDRESS:{PORT}")
    print("\n" + "="*50 + "\n")
    
    # Run server
    app.run(host='0.0.0.0', port=PORT, debug=True)
