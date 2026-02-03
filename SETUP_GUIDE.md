# Quick Setup Guide

## Step 1: Backend Setup (5 minutes)

1. **Open terminal in `backend-server` folder:**
```bash
cd backend-server
```

2. **Install dependencies:**
```bash
npm install
```

3. **Start server:**
```bash
npm start
```

Server will run on `http://localhost:3000`

**Important:** Note your computer's IP address:
- Windows: Run `ipconfig` in CMD, look for IPv4 Address
- Mac/Linux: Run `ifconfig` or `ip addr`, look for inet address

## Step 2: Android Studio Setup (10 minutes)

1. **Open Android Studio**
2. **Open Project:** File → Open → Select `android-app` folder
3. **Wait for Gradle sync** (first time takes 5-10 minutes)

4. **Get Google Maps API Key:**
   - Go to: https://console.cloud.google.com/
   - Create new project (or use existing)
   - Enable "Maps SDK for Android"
   - Create API Key
   - Copy the key

5. **Add API Key to AndroidManifest.xml:**
   - Open: `android-app/src/main/AndroidManifest.xml`
   - Find: `android:value="YOUR_GOOGLE_MAPS_API_KEY"`
   - Replace with your actual API key

6. **Update Backend URL:**
   - Open: `android-app/src/main/java/com/livelocationtracker/network/RetrofitClient.kt`
   - Find: `private const val BASE_URL = "http://10.0.2.2:3000/"`
   - **For Emulator:** Keep `10.0.2.2:3000`
   - **For Real Device:** Change to `http://YOUR_IP:3000/` (e.g., `http://192.168.1.100:3000/`)

## Step 3: Run the App

1. **Connect device or start emulator**
2. **Click Run button** in Android Studio
3. **Test the app:**
   - Sign up with email/password
   - Grant location permission
   - Move around to see location tracking

## Troubleshooting

### Backend not connecting?
- **Emulator:** Use `10.0.2.2:3000`
- **Real Device:** 
  - Ensure phone and computer on same WiFi
  - Use computer's IP address (not localhost)
  - Check firewall allows port 3000

### Maps not showing?
- Verify Google Maps API key is correct
- Check API key has no restrictions (or add your app's package name)
- Ensure Maps SDK for Android is enabled

### Location not updating?
- Check app permissions in Settings
- Ensure GPS is enabled
- Check if location service is running (notification should appear)

## Testing Backend

Open browser or use curl:
```bash
# Health check
http://localhost:3000/api/health

# Sign up
curl -X POST http://localhost:3000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"123456"}'
```

## Database Location

Backend creates `database.sqlite` file in `backend-server` folder automatically.

You can view it using SQLite browser or command line:
```bash
sqlite3 backend-server/database.sqlite
.tables
SELECT * FROM locations;
```
