package com.livelocationtracker.service

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Intent
import android.location.Location
import android.os.Build
import android.os.IBinder
import android.os.Looper
import androidx.core.app.NotificationCompat
import com.google.android.gms.location.*
import com.livelocationtracker.R
import com.livelocationtracker.data.model.LocationData
import com.livelocationtracker.data.model.LocationUpdateRequest
import com.livelocationtracker.network.RetrofitClient
import com.livelocationtracker.ui.MainTrackingActivity
import com.livelocationtracker.utils.SharedPreferencesManager
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import java.util.concurrent.TimeUnit

class LocationTrackingService : Service() {
    
    private val serviceScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private lateinit var fusedLocationClient: FusedLocationProviderClient
    private lateinit var locationCallback: LocationCallback
    private lateinit var prefsManager: SharedPreferencesManager
    
    private val locationRequest = LocationRequest.Builder(
        Priority.PRIORITY_HIGH_ACCURACY,
        TimeUnit.SECONDS.toMillis(10) // Update every 10 seconds
    ).apply {
        setMinUpdateIntervalMillis(TimeUnit.SECONDS.toMillis(5))
        setMaxUpdateDelayMillis(TimeUnit.SECONDS.toMillis(15))
    }.build()
    
    companion object {
        private const val NOTIFICATION_ID = 1
        private const val CHANNEL_ID = "location_tracking_channel"
        const val ACTION_STOP_TRACKING = "com.livelocationtracker.STOP_TRACKING"
    }
    
    override fun onCreate() {
        super.onCreate()
        fusedLocationClient = LocationServices.getFusedLocationProviderClient(this)
        prefsManager = SharedPreferencesManager.getInstance(this)
        createNotificationChannel()
        setupLocationCallback()
    }
    
    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACTION_STOP_TRACKING -> {
                stopTracking()
                stopSelf()
            }
            else -> {
                startForeground(NOTIFICATION_ID, createNotification())
                startLocationUpdates()
            }
        }
        return START_STICKY
    }
    
    override fun onBind(intent: Intent?): IBinder? = null
    
    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                CHANNEL_ID,
                "Location Tracking",
                NotificationManager.IMPORTANCE_LOW
            ).apply {
                description = "Tracks your live location"
            }
            val notificationManager = getSystemService(NotificationManager::class.java)
            notificationManager.createNotificationChannel(channel)
        }
    }
    
    private fun createNotification(): Notification {
        val intent = Intent(this, MainTrackingActivity::class.java)
        val pendingIntent = PendingIntent.getActivity(
            this, 0, intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        
        val stopIntent = Intent(this, LocationTrackingService::class.java).apply {
            action = ACTION_STOP_TRACKING
        }
        val stopPendingIntent = PendingIntent.getService(
            this, 0, stopIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        
        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setContentTitle("Live Location Tracking")
            .setContentText("Tracking your location...")
            .setSmallIcon(R.drawable.ic_location)
            .setContentIntent(pendingIntent)
            .addAction(R.drawable.ic_stop, "Stop", stopPendingIntent)
            .setOngoing(true)
            .build()
    }
    
    private fun setupLocationCallback() {
        locationCallback = object : LocationCallback() {
            override fun onLocationResult(locationResult: LocationResult) {
                locationResult.lastLocation?.let { location ->
                    handleLocationUpdate(location)
                }
            }
        }
    }
    
    private fun startLocationUpdates() {
        try {
            fusedLocationClient.requestLocationUpdates(
                locationRequest,
                locationCallback,
                Looper.getMainLooper()
            )
        } catch (e: SecurityException) {
            e.printStackTrace()
        }
    }
    
    private fun handleLocationUpdate(location: Location) {
        val locationData = LocationData(
            latitude = location.latitude,
            longitude = location.longitude,
            timestamp = System.currentTimeMillis(),
            accuracy = location.accuracy,
            speed = location.speed
        )
        
        // Send to backend
        sendLocationToBackend(locationData)
        
        // Broadcast to activity
        val intent = Intent("LOCATION_UPDATE")
        intent.putExtra("latitude", location.latitude)
        intent.putExtra("longitude", location.longitude)
        intent.putExtra("timestamp", locationData.timestamp)
        sendBroadcast(intent)
    }
    
    private fun sendLocationToBackend(locationData: LocationData) {
        val userId = prefsManager.getUserId() ?: return
        val token = prefsManager.getAuthToken() ?: return
        
        serviceScope.launch {
            try {
                val request = LocationUpdateRequest(
                    userId = userId,
                    latitude = locationData.latitude,
                    longitude = locationData.longitude,
                    timestamp = locationData.timestamp,
                    accuracy = locationData.accuracy,
                    speed = locationData.speed
                )
                
                val response = RetrofitClient.apiService.updateLocation(
                    "Bearer $token",
                    request
                )
                
                if (!response.isSuccessful) {
                    android.util.Log.e("LocationService", "Failed to send location: ${response.message()}")
                }
            } catch (e: Exception) {
                android.util.Log.e("LocationService", "Error sending location: ${e.message}")
            }
        }
    }
    
    private fun stopTracking() {
        fusedLocationClient.removeLocationUpdates(locationCallback)
    }
    
    override fun onDestroy() {
        super.onDestroy()
        stopTracking()
    }
}
