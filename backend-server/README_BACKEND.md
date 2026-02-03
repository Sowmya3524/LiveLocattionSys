# Backend Server - Quick Start

## Prerequisites
- Node.js installed (download from https://nodejs.org/)

## Installation & Run

### Windows (Easy Way)
1. Double-click: `START_SERVER.bat`

### Manual Way
```bash
# Install dependencies (first time only)
npm install

# Start server
npm start
```

## Server Details
- **Port:** 3000
- **URL:** http://localhost:3000
- **Health Check:** http://localhost:3000/api/health

## For Android App Connection

### If using Android Emulator:
- Backend URL: `http://10.0.2.2:3000/`

### If using Real Device:
- Find your computer's IP address:
  - Windows: Run `ipconfig` in CMD
  - Look for "IPv4 Address" (e.g., 192.168.1.100)
- Backend URL: `http://YOUR_IP:3000/` (e.g., `http://192.168.1.100:3000/`)

## API Endpoints

### Authentication
- `POST /api/auth/signup` - Create account
- `POST /api/auth/login` - Login

### Location
- `POST /api/location/update` - Send location (requires auth token)
- `GET /api/location/path/:userId` - Get travel path (requires auth token)

## Database
- SQLite database: `database.sqlite` (auto-created)
- Stores: users, locations, places

## Troubleshooting

### Port 3000 already in use?
Change port in `server.js`:
```javascript
const PORT = process.env.PORT || 3001; // Change to 3001
```

### Can't connect from Android?
- Check firewall allows port 3000
- Ensure phone and computer on same WiFi
- Use correct IP address (not localhost)
