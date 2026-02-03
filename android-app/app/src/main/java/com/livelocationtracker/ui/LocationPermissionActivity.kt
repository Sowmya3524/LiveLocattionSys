package com.livelocationtracker.ui

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import com.livelocationtracker.R
import com.livelocationtracker.databinding.ActivityLocationPermissionBinding
import com.livelocationtracker.utils.SharedPreferencesManager

class LocationPermissionActivity : AppCompatActivity() {
    private lateinit var binding: ActivityLocationPermissionBinding
    private lateinit var prefsManager: SharedPreferencesManager
    
    private val locationPermissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestMultiplePermissions()
    ) { permissions ->
        val fineLocationGranted = permissions[Manifest.permission.ACCESS_FINE_LOCATION] ?: false
        val coarseLocationGranted = permissions[Manifest.permission.ACCESS_COARSE_LOCATION] ?: false
        
        if (fineLocationGranted || coarseLocationGranted) {
            // Foreground permission granted
            prefsManager.setLocationPermissionGranted(true)
            Toast.makeText(this, "Location permission granted", Toast.LENGTH_SHORT).show()
            
            // Request background permission separately on Android 10+
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                requestBackgroundLocationPermission()
            } else {
                startTracking()
            }
        } else {
            // Permission denied
            showPermissionDeniedDialog()
        }
    }
    
    private val backgroundPermissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        // Whether background permission is granted or not, proceed to tracking
        // Foreground location is already granted at this point
        if (granted) {
            Toast.makeText(this, "Background location enabled", Toast.LENGTH_SHORT).show()
        }
        startTracking()
    }
    
    private fun requestBackgroundLocationPermission() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            AlertDialog.Builder(this)
                .setTitle("Background Location")
                .setMessage(
                    "To track your location when the app is in the background, please select " +
                    "\"Allow all the time\" on the next screen."
                )
                .setPositiveButton("Continue") { _, _ ->
                    backgroundPermissionLauncher.launch(Manifest.permission.ACCESS_BACKGROUND_LOCATION)
                }
                .setNegativeButton("Skip") { _, _ ->
                    startTracking()
                }
                .show()
        }
    }
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityLocationPermissionBinding.inflate(layoutInflater)
        setContentView(binding.root)
        
        prefsManager = SharedPreferencesManager.getInstance(this)
        
        // Check if permission already granted
        if (checkLocationPermission()) {
            prefsManager.setLocationPermissionGranted(true)
            startTracking()
            return
        }
        
        setupClickListeners()
    }
    
    private fun setupClickListeners() {
        binding.btnGrantPermission.setOnClickListener {
            requestLocationPermission()
        }
        
        binding.btnSkip.setOnClickListener {
            showPermissionDeniedDialog()
        }
    }
    
    private fun checkLocationPermission(): Boolean {
        return ContextCompat.checkSelfPermission(
            this,
            Manifest.permission.ACCESS_FINE_LOCATION
        ) == PackageManager.PERMISSION_GRANTED ||
        ContextCompat.checkSelfPermission(
            this,
            Manifest.permission.ACCESS_COARSE_LOCATION
        ) == PackageManager.PERMISSION_GRANTED
    }
    
    private fun requestLocationPermission() {
        // Only request foreground permissions here
        // Background location will be requested separately after foreground is granted
        val permissionsToRequest = arrayOf(
            Manifest.permission.ACCESS_FINE_LOCATION,
            Manifest.permission.ACCESS_COARSE_LOCATION
        )
        
        locationPermissionLauncher.launch(permissionsToRequest)
    }
    
    private fun showPermissionDeniedDialog() {
        AlertDialog.Builder(this)
            .setTitle("Location Permission Required")
            .setMessage(
                "This app needs location permission to track your live location and show " +
                "where you've traveled. Without this permission, the app cannot function properly.\n\n" +
                "Please grant location permission in app settings."
            )
            .setPositiveButton("Grant Permission") { _, _ ->
                requestLocationPermission()
            }
            .setNegativeButton("Cancel") { _, _ ->
                // User can still proceed but tracking won't work
                Toast.makeText(
                    this,
                    "Location tracking disabled. You can enable it later in settings.",
                    Toast.LENGTH_LONG
                ).show()
            }
            .setCancelable(false)
            .show()
    }
    
    private fun startTracking() {
        startActivity(Intent(this, MainTrackingActivity::class.java))
        finish()
    }
}
