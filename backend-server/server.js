const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const jwt = require('jsonwebtoken');
const bcrypt = require('bcryptjs');
const sqlite3 = require('sqlite3').verbose();
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;
const JWT_SECRET = process.env.JWT_SECRET || 'your-secret-key-change-in-production';

// Middleware
app.use(cors());
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));

// Database setup
const dbPath = path.join(__dirname, 'database.sqlite');
const db = new sqlite3.Database(dbPath);

// Initialize database tables
db.serialize(() => {
    // Users table
    db.run(`CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )`);

    // Locations table - stores all location updates
    db.run(`CREATE TABLE IF NOT EXISTS locations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT NOT NULL,
        latitude REAL NOT NULL,
        longitude REAL NOT NULL,
        timestamp INTEGER NOT NULL,
        accuracy REAL,
        speed REAL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )`);

    // Places table - stores visited places (locations where user stayed)
    db.run(`CREATE TABLE IF NOT EXISTS places (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT NOT NULL,
        latitude REAL NOT NULL,
        longitude REAL NOT NULL,
        arrival_time INTEGER NOT NULL,
        departure_time INTEGER,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )`);

    // Create index for faster queries
    db.run(`CREATE INDEX IF NOT EXISTS idx_locations_user_timestamp 
        ON locations(user_id, timestamp)`);
    db.run(`CREATE INDEX IF NOT EXISTS idx_places_user 
        ON places(user_id)`);
});

// Helper function to generate JWT token
function generateToken(userId) {
    return jwt.sign({ userId }, JWT_SECRET, { expiresIn: '30d' });
}

// Middleware to verify JWT token
function verifyToken(req, res, next) {
    const token = req.headers['authorization']?.split(' ')[1];
    
    if (!token) {
        return res.status(401).json({ success: false, message: 'No token provided' });
    }

    jwt.verify(token, JWT_SECRET, (err, decoded) => {
        if (err) {
            return res.status(401).json({ success: false, message: 'Invalid token' });
        }
        req.userId = decoded.userId;
        next();
    });
}

// Generate unique user ID
function generateUserId() {
    return 'user_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
}

// ==================== AUTHENTICATION ROUTES ====================

// Sign Up
app.post('/api/auth/signup', async (req, res) => {
    try {
        const { email, password } = req.body;

        if (!email || !password) {
            return res.status(400).json({
                success: false,
                message: 'Email and password are required'
            });
        }

        // Check if user already exists
        db.get('SELECT * FROM users WHERE email = ?', [email], async (err, user) => {
            if (err) {
                return res.status(500).json({
                    success: false,
                    message: 'Database error'
                });
            }

            if (user) {
                return res.status(400).json({
                    success: false,
                    message: 'User already exists'
                });
            }

            // Hash password
            const hashedPassword = await bcrypt.hash(password, 10);
            const userId = generateUserId();

            // Insert user
            db.run(
                'INSERT INTO users (id, email, password) VALUES (?, ?, ?)',
                [userId, email, hashedPassword],
                function(err) {
                    if (err) {
                        return res.status(500).json({
                            success: false,
                            message: 'Error creating user'
                        });
                    }

                    const token = generateToken(userId);
                    res.json({
                        success: true,
                        message: 'User created successfully',
                        token: token,
                        user: {
                            id: userId,
                            email: email
                        }
                    });
                }
            );
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            message: 'Server error: ' + error.message
        });
    }
});

// Login
app.post('/api/auth/login', (req, res) => {
    try {
        const { email, password } = req.body;

        if (!email || !password) {
            return res.status(400).json({
                success: false,
                message: 'Email and password are required'
            });
        }

        // Find user
        db.get('SELECT * FROM users WHERE email = ?', [email], async (err, user) => {
            if (err) {
                return res.status(500).json({
                    success: false,
                    message: 'Database error'
                });
            }

            if (!user) {
                return res.status(401).json({
                    success: false,
                    message: 'Invalid email or password'
                });
            }

            // Verify password
            const isValidPassword = await bcrypt.compare(password, user.password);
            if (!isValidPassword) {
                return res.status(401).json({
                    success: false,
                    message: 'Invalid email or password'
                });
            }

            const token = generateToken(user.id);
            res.json({
                success: true,
                message: 'Login successful',
                token: token,
                user: {
                    id: user.id,
                    email: user.email
                }
            });
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            message: 'Server error: ' + error.message
        });
    }
});

// ==================== LOCATION ROUTES ====================

// Update location (receives live location updates)
app.post('/api/location/update', verifyToken, (req, res) => {
    try {
        const { latitude, longitude, timestamp, accuracy, speed } = req.body;
        const userId = req.userId;

        if (!latitude || !longitude || !timestamp) {
            return res.status(400).json({
                success: false,
                message: 'Latitude, longitude, and timestamp are required'
            });
        }

        // Insert location update
        db.run(
            `INSERT INTO locations (user_id, latitude, longitude, timestamp, accuracy, speed) 
             VALUES (?, ?, ?, ?, ?, ?)`,
            [userId, latitude, longitude, timestamp, accuracy || null, speed || null],
            function(err) {
                if (err) {
                    console.error('Error saving location:', err);
                    return res.status(500).json({
                        success: false,
                        message: 'Error saving location'
                    });
                }

                // Check if user has been at this location for a while (place detection)
                // This is a simple implementation - you can enhance it
                const locationId = this.lastID;
                
                res.json({
                    success: true,
                    message: 'Location updated successfully',
                    locationId: locationId
                });
            }
        );
    } catch (error) {
        res.status(500).json({
            success: false,
            message: 'Server error: ' + error.message
        });
    }
});

// Get location path (travel history)
app.get('/api/location/path/:userId', verifyToken, (req, res) => {
    try {
        const userId = req.params.userId;

        // Verify user can only access their own data
        if (userId !== req.userId) {
            return res.status(403).json({
                success: false,
                message: 'Access denied'
            });
        }

        // Get all locations for user, ordered by timestamp
        db.all(
            `SELECT latitude, longitude, timestamp, accuracy, speed 
             FROM locations 
             WHERE user_id = ? 
             ORDER BY timestamp ASC`,
            [userId],
            (err, locations) => {
                if (err) {
                    return res.status(500).json({
                        success: false,
                        message: 'Error fetching locations'
                    });
                }

                res.json(locations);
            }
        );
    } catch (error) {
        res.status(500).json({
            success: false,
            message: 'Server error: ' + error.message
        });
    }
});

// Get places visited
app.get('/api/location/places/:userId', verifyToken, (req, res) => {
    try {
        const userId = req.params.userId;

        if (userId !== req.userId) {
            return res.status(403).json({
                success: false,
                message: 'Access denied'
            });
        }

        db.all(
            `SELECT * FROM places WHERE user_id = ? ORDER BY arrival_time DESC`,
            [userId],
            (err, places) => {
                if (err) {
                    return res.status(500).json({
                        success: false,
                        message: 'Error fetching places'
                    });
                }

                res.json(places);
            }
        );
    } catch (error) {
        res.status(500).json({
            success: false,
            message: 'Server error: ' + error.message
        });
    }
});

// Health check
app.get('/api/health', (req, res) => {
    res.json({ success: true, message: 'Server is running' });
});

// Start server
app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
    console.log(`Health check: http://localhost:${PORT}/api/health`);
});

// Graceful shutdown
process.on('SIGINT', () => {
    db.close((err) => {
        if (err) {
            console.error(err.message);
        }
        console.log('Database connection closed.');
        process.exit(0);
    });
});
