package com.livelocationtracker.ui

import android.Manifest
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.location.Location
import android.os.Bundle
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import com.google.android.gms.location.FusedLocationProviderClient
import com.google.android.gms.location.LocationServices
import com.google.android.gms.maps.CameraUpdateFactory
import com.google.android.gms.maps.GoogleMap
import com.google.android.gms.maps.OnMapReadyCallback
import com.google.android.gms.maps.SupportMapFragment
import com.google.android.gms.maps.model.LatLng
import com.google.android.gms.maps.model.MarkerOptions
import com.google.android.gms.maps.model.PolylineOptions
import com.livelocationtracker.R
import com.livelocationtracker.databinding.ActivityMainTrackingBinding
import com.livelocationtracker.service.LocationTrackingService
import com.livelocationtracker.utils.SharedPreferencesManager

class MainTrackingActivity : AppCompatActivity(), OnMapReadyCallback {
    private lateinit var binding: ActivityMainTrackingBinding
    private lateinit var googleMap: GoogleMap
    private lateinit var fusedLocationClient: FusedLocationProviderClient
    private lateinit var prefsManager: SharedPreferencesManager
    
    private val locationPath = mutableListOf<LatLng>()
    private var currentLocationMarker: com.google.android.gms.maps.model.Marker? = null
    
    private val locationUpdateReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            val latitude = intent?.getDoubleExtra("latitude", 0.0) ?: 0.0
            val longitude = intent?.getDoubleExtra("longitude", 0.0) ?: 0.0
            val timestamp = intent?.getLongExtra("timestamp", 0L) ?: 0L
            
            if (latitude != 0.0 && longitude != 0.0) {
                updateMapLocation(latitude, longitude)
            }
        }
    }
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainTrackingBinding.inflate(layoutInflater)
        setContentView(binding.root)
        
        prefsManager = SharedPreferencesManager.getInstance(this)
        fusedLocationClient = LocationServices.getFusedLocationProviderClient(this)
        
        setupMap()
        setupClickListeners()
        startLocationTracking()
        
        // Register broadcast receiver
        registerReceiver(locationUpdateReceiver, IntentFilter("LOCATION_UPDATE"))
    }
    
    private fun setupMap() {
        val mapFragment = supportFragmentManager
            .findFragmentById(R.id.map) as SupportMapFragment
        mapFragment.getMapAsync(this)
    }
    
    override fun onMapReady(map: GoogleMap) {
        googleMap = map
        
        // Enable location button
        if (ContextCompat.checkSelfPermission(
                this,
                Manifest.permission.ACCESS_FINE_LOCATION
            ) == PackageManager.PERMISSION_GRANTED
        ) {
            googleMap.isMyLocationEnabled = true
            getCurrentLocation()
        }
        
        // Setup map style
        googleMap.uiSettings.isMyLocationButtonEnabled = true
        googleMap.uiSettings.isZoomControlsEnabled = true
    }
    
    private fun setupClickListeners() {
        binding.btnStopTracking.setOnClickListener {
            stopLocationTracking()
        }
        
        binding.btnLogout.setOnClickListener {
            logout()
        }
    }
    
    private fun getCurrentLocation() {
        if (ContextCompat.checkSelfPermission(
                this,
                Manifest.permission.ACCESS_FINE_LOCATION
            ) == PackageManager.PERMISSION_GRANTED
        ) {
            fusedLocationClient.lastLocation.addOnSuccessListener { location: Location? ->
                location?.let {
                    updateMapLocation(it.latitude, it.longitude)
                }
            }
        }
    }
    
    private fun updateMapLocation(latitude: Double, longitude: Double) {
        val latLng = LatLng(latitude, longitude)
        
        // Add to path
        locationPath.add(latLng)
        
        // Update or create current location marker
        if (currentLocationMarker == null) {
            currentLocationMarker = googleMap.addMarker(
                MarkerOptions()
                    .position(latLng)
                    .title("Current Location")
            )
        } else {
            currentLocationMarker?.position = latLng
        }
        
        // Draw path
        if (locationPath.size > 1) {
            googleMap.addPolyline(
                PolylineOptions()
                    .addAll(locationPath)
                    .color(android.graphics.Color.BLUE)
                    .width(5f)
            )
        }
        
        // Move camera to current location
        googleMap.animateCamera(CameraUpdateFactory.newLatLngZoom(latLng, 15f))
        
        // Update UI
        binding.tvCurrentLocation.text = "Lat: $latitude\nLng: $longitude"
        binding.tvPathPoints.text = "Path Points: ${locationPath.size}"
    }
    
    private fun startLocationTracking() {
        val serviceIntent = Intent(this, LocationTrackingService::class.java)
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.O) {
            startForegroundService(serviceIntent)
        } else {
            startService(serviceIntent)
        }
        
        binding.btnStopTracking.text = "Stop Tracking"
        Toast.makeText(this, "Location tracking started", Toast.LENGTH_SHORT).show()
    }
    
    private fun stopLocationTracking() {
        val serviceIntent = Intent(this, LocationTrackingService::class.java)
        serviceIntent.action = LocationTrackingService.ACTION_STOP_TRACKING
        startService(serviceIntent)
        
        binding.btnStopTracking.text = "Start Tracking"
        Toast.makeText(this, "Location tracking stopped", Toast.LENGTH_SHORT).show()
    }
    
    private fun logout() {
        prefsManager.clearUserData()
        prefsManager.setLocationPermissionGranted(false)
        
        stopLocationTracking()
        
        val intent = Intent(this, LoginActivity::class.java)
        intent.flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK
        startActivity(intent)
        finish()
    }
    
    override fun onDestroy() {
        super.onDestroy()
        unregisterReceiver(locationUpdateReceiver)
    }
}
