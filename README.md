# Live Location Tracker - Android App with Backend

A complete Android application that tracks live location and sends data to a backend server in real-time.

## Features

- ✅ User Authentication (Login & Sign Up)
- ✅ Location Permission Handling
- ✅ Live Location Tracking
- ✅ Travel Path Visualization on Map
- ✅ Real-time Backend Updates
- ✅ Location Data Storage

## Project Structure

```
.
├── android-app/              # Android application (Kotlin)
│   ├── src/main/
│   │   ├── java/com/livelocationtracker/
│   │   │   ├── ui/           # Activities (Login, SignUp, Tracking)
│   │   │   ├── service/      # Location tracking service
│   │   │   ├── network/      # API service & Retrofit client
│   │   │   ├── data/model/   # Data models
│   │   │   └── utils/        # SharedPreferences manager
│   │   └── res/              # Layouts, strings, drawables
│   └── build.gradle
│
└── backend-server/           # Node.js backend server
    ├── server.js             # Main server file
    ├── package.json
    └── database.sqlite       # SQLite database (auto-created)
```

## Setup Instructions

### 1. Backend Server Setup

1. Navigate to backend folder:
```bash
cd backend-server
```

2. Install dependencies:
```bash
npm install
```

3. Start the server:
```bash
npm start
# Or for development with auto-reload:
npm run dev
```

The server will run on `http://localhost:3000`

**For Android Emulator:** Use `http://10.0.2.2:3000`  
**For Real Device:** Use `http://YOUR_IP_ADDRESS:3000` (e.g., `http://192.168.1.100:3000`)

### 2. Android App Setup

1. Open Android Studio
2. Open the `android-app` folder as a project
3. Update the backend URL in `RetrofitClient.kt`:
   - Open: `android-app/src/main/java/com/livelocationtracker/network/RetrofitClient.kt`
   - Change `BASE_URL` to your backend server URL:
     ```kotlin
     // For emulator:
     private const val BASE_URL = "http://10.0.2.2:3000/"
     
     // For real device (replace with your computer's IP):
     private const val BASE_URL = "http://192.168.1.100:3000/"
     ```

4. Get Google Maps API Key:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a project and enable Maps SDK for Android
   - Create an API key
   - Add the key to `android-app/src/main/AndroidManifest.xml`:
     ```xml
     <meta-data
         android:name="com.google.android.geo.API_KEY"
         android:value="YOUR_API_KEY_HERE"/>
     ```

5. Sync Gradle and build the project

## How It Works

### Authentication Flow
1. User signs up or logs in
2. Backend validates credentials and returns JWT token
3. Token is stored securely in SharedPreferences
4. Token is sent with every API request

### Location Tracking Flow
1. After login, app requests location permission
2. Once granted, starts foreground service for location tracking
3. Location updates every 10 seconds
4. Each update is sent to backend via POST `/api/location/update`
5. Backend stores location in SQLite database
6. Map shows current location and travel path

### Backend API Endpoints

#### Authentication
- `POST /api/auth/signup` - Create new user account
- `POST /api/auth/login` - Login user

#### Location
- `POST /api/location/update` - Send location update (requires auth)
- `GET /api/location/path/:userId` - Get travel path (requires auth)
- `GET /api/location/places/:userId` - Get visited places (requires auth)

## Database Schema

### Users Table
- `id` - Unique user ID
- `email` - User email (unique)
- `password` - Hashed password
- `created_at` - Account creation timestamp

### Locations Table
- `id` - Auto-increment ID
- `user_id` - Foreign key to users
- `latitude` - Location latitude
- `longitude` - Location longitude
- `timestamp` - Location timestamp
- `accuracy` - GPS accuracy
- `speed` - Movement speed
- `created_at` - Record creation time

### Places Table
- `id` - Auto-increment ID
- `user_id` - Foreign key to users
- `latitude` - Place latitude
- `longitude` - Place longitude
- `arrival_time` - When user arrived
- `departure_time` - When user left
- `created_at` - Record creation time

## Testing

### Test Backend
```bash
# Health check
curl http://localhost:3000/api/health

# Sign up
curl -X POST http://localhost:3000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# Login
curl -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

### Test Android App
1. Run on Android Emulator or real device
2. Sign up with a new account
3. Grant location permission
4. Move around (or use emulator location controls)
5. Check backend database for stored locations

## Troubleshooting

### Backend Connection Issues
- **Emulator:** Use `10.0.2.2` instead of `localhost`
- **Real Device:** Ensure phone and computer are on same WiFi network
- Check firewall settings
- Verify backend server is running

### Location Not Updating
- Check location permissions in app settings
- Ensure GPS is enabled on device
- Check if location services are running
- Verify backend URL is correct

### Maps Not Showing
- Verify Google Maps API key is correct
- Check API key restrictions in Google Cloud Console
- Ensure Maps SDK for Android is enabled

## Security Notes

- Change `JWT_SECRET` in production
- Use HTTPS in production
- Implement rate limiting
- Add input validation
- Use environment variables for sensitive data

## Next Steps

- Add place detection (when user stays at location for X minutes)
- Add geofencing
- Add location history view
- Add export location data feature
- Add real-time location sharing
- Add WebSocket for real-time updates

## License

This project is for educational purposes.
