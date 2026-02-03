"""
Live Location Tracker - Python Backend Server with Supabase
Flask-based REST API for user authentication and location tracking
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from supabase import create_client, Client
import bcrypt
import jwt
import os
from datetime import datetime, timedelta
from functools import wraps
import uuid

app = Flask(__name__)
CORS(app)

# ==================== CONFIGURATION ====================
# ⚠️ PUT YOUR SUPABASE CREDENTIALS HERE ⚠️

SUPABASE_URL = "https://oxgaqyezybcfosndsilz.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im94Z2FxeWV6eWJjZm9zbmRzaWx6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzAwOTkxNjcsImV4cCI6MjA4NTY3NTE2N30.Q0Ei1oVjckJktyiNHpgR45LxhZjcIhqa35S63zhX1Ug"

# =========================================================

PORT = int(os.environ.get('PORT', 3000))
JWT_SECRET = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')

# Initialize Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


# ==================== HELPER FUNCTIONS ====================

def generate_user_id():
    """Generate unique user ID"""
    return str(uuid.uuid4())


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
        
        # Check if user already exists
        existing = supabase.table('users').select('*').eq('email', email).execute()
        
        if existing.data and len(existing.data) > 0:
            return jsonify({
                'success': False,
                'message': 'User already exists'
            }), 400
        
        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        user_id = generate_user_id()
        
        # Insert user into Supabase
        result = supabase.table('users').insert({
            'id': user_id,
            'email': email,
            'password_hash': hashed_password.decode('utf-8')
        }).execute()
        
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
        
        # Find user in Supabase
        result = supabase.table('users').select('*').eq('email', email).execute()
        
        if not result.data or len(result.data) == 0:
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401
        
        user = result.data[0]
        
        # Verify password
        if not bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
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
        
        # Insert into Supabase - this will trigger real-time updates!
        result = supabase.table('locations').insert({
            'user_id': user_id,
            'latitude': latitude,
            'longitude': longitude,
            'timestamp': timestamp,
            'accuracy': accuracy,
            'speed': speed
        }).execute()
        
        location_id = result.data[0]['id'] if result.data else None
        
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
        
        result = supabase.table('locations')\
            .select('latitude, longitude, timestamp, accuracy, speed')\
            .eq('user_id', user_id)\
            .order('timestamp', desc=False)\
            .execute()
        
        return jsonify(result.data)
        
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
        result = supabase.table('users').select('id, email, created_at').execute()
        
        return jsonify({
            'success': True,
            'users': result.data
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
        result = supabase.table('locations')\
            .select('latitude, longitude, timestamp, accuracy, speed, created_at')\
            .eq('user_id', user_id)\
            .order('timestamp', desc=True)\
            .limit(100)\
            .execute()
        
        return jsonify({
            'success': True,
            'locations': result.data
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
        # Get all users with their latest location
        users_result = supabase.table('users').select('id, email').execute()
        
        locations = []
        for user in users_result.data:
            loc_result = supabase.table('locations')\
                .select('latitude, longitude, timestamp, accuracy, speed')\
                .eq('user_id', user['id'])\
                .order('timestamp', desc=True)\
                .limit(1)\
                .execute()
            
            if loc_result.data and len(loc_result.data) > 0:
                loc = loc_result.data[0]
                locations.append({
                    'id': user['id'],
                    'email': user['email'],
                    'latitude': loc['latitude'],
                    'longitude': loc['longitude'],
                    'timestamp': loc['timestamp'],
                    'accuracy': loc['accuracy'],
                    'speed': loc['speed']
                })
        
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
        'message': 'Server is running with Supabase',
        'timestamp': datetime.utcnow().isoformat()
    })


@app.route('/', methods=['GET'])
def home():
    """Home page"""
    return jsonify({
        'message': 'Live Location Tracker Backend API (Supabase)',
        'version': '2.0.0',
        'database': 'Supabase',
        'endpoints': {
            'health': '/api/health',
            'signup': 'POST /api/auth/signup',
            'login': 'POST /api/auth/login',
            'update_location': 'POST /api/location/update',
            'get_path': 'GET /api/location/path/<userId>',
            'admin_users': 'GET /api/admin/users',
            'admin_locations': 'GET /api/admin/locations/<userId>',
            'admin_latest': 'GET /api/admin/latest-locations'
        }
    })


# ==================== MAIN ====================

if __name__ == '__main__':
    print("\n" + "="*50)
    print("   Live Location Tracker - Supabase Backend")
    print("="*50)
    
    # Check if Supabase is configured
    if "YOUR_SUPABASE" in SUPABASE_URL or "YOUR_SUPABASE" in SUPABASE_KEY:
        print("\n⚠️  WARNING: Supabase credentials not configured!")
        print("   Please edit server_supabase.py and add your:")
        print("   - SUPABASE_URL")
        print("   - SUPABASE_KEY")
        print("\n" + "="*50 + "\n")
    else:
        print(f"\n✅ Connected to Supabase: {SUPABASE_URL}")
    
    print(f"\n🚀 Server starting on http://localhost:{PORT}")
    print(f"📍 Health check: http://localhost:{PORT}/api/health")
    print(f"\n📱 For Android Emulator use: http://10.0.2.2:{PORT}")
    print(f"📱 For Real Device use: http://YOUR_IP_ADDRESS:{PORT}")
    print("\n" + "="*50 + "\n")
    
    # Run server
    app.run(host='0.0.0.0', port=PORT, debug=True)
