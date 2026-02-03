package com.livelocationtracker.ui

import android.content.Intent
import android.os.Bundle
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.livelocationtracker.R
import com.livelocationtracker.data.model.LoginRequest
import com.livelocationtracker.databinding.ActivityLoginBinding
import com.livelocationtracker.network.RetrofitClient
import com.livelocationtracker.utils.SharedPreferencesManager
import kotlinx.coroutines.launch

class LoginActivity : AppCompatActivity() {
    private lateinit var binding: ActivityLoginBinding
    private lateinit var prefsManager: SharedPreferencesManager
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityLoginBinding.inflate(layoutInflater)
        setContentView(binding.root)
        
        prefsManager = SharedPreferencesManager.getInstance(this)
        
        // Check if user is already logged in
        if (prefsManager.isLoggedIn()) {
            navigateToNextScreen()
            return
        }
        
        setupClickListeners()
    }
    
    private fun setupClickListeners() {
        binding.btnLogin.setOnClickListener {
            performLogin()
        }
        
        binding.tvSignUp.setOnClickListener {
            startActivity(Intent(this, SignUpActivity::class.java))
        }
    }
    
    private fun performLogin() {
        val email = binding.etEmail.text.toString().trim()
        val password = binding.etPassword.text.toString().trim()
        
        android.util.Log.d("LoginActivity", "Login button clicked")
        
        if (email.isEmpty() || password.isEmpty()) {
            Toast.makeText(this, "Please fill all fields", Toast.LENGTH_SHORT).show()
            return
        }
        
        if (!android.util.Patterns.EMAIL_ADDRESS.matcher(email).matches()) {
            Toast.makeText(this, "Please enter valid email", Toast.LENGTH_SHORT).show()
            return
        }
        
        android.util.Log.d("LoginActivity", "Starting login for: $email")
        
        binding.btnLogin.isEnabled = false
        binding.progressBar.visibility = android.view.View.VISIBLE
        
        lifecycleScope.launch {
            try {
                android.util.Log.d("LoginActivity", "Making API request...")
                val request = LoginRequest(email, password)
                val response = RetrofitClient.apiService.login(request)
                
                android.util.Log.d("LoginActivity", "Response code: ${response.code()}")
                
                if (response.isSuccessful && response.body()?.success == true) {
                    val authResponse = response.body()!!
                    val token = authResponse.token ?: ""
                    val userId = authResponse.user?.id ?: ""
                    
                    android.util.Log.d("LoginActivity", "Login successful, userId: $userId")
                    
                    // Save user data
                    prefsManager.saveUser(userId, email, token)
                    
                    Toast.makeText(this@LoginActivity, "Login successful", Toast.LENGTH_SHORT).show()
                    navigateToNextScreen()
                } else {
                    val errorMessage = response.body()?.message ?: "Login failed"
                    android.util.Log.e("LoginActivity", "Login failed: $errorMessage")
                    Toast.makeText(this@LoginActivity, errorMessage, Toast.LENGTH_SHORT).show()
                }
            } catch (e: Exception) {
                android.util.Log.e("LoginActivity", "Login exception: ${e.message}", e)
                Toast.makeText(
                    this@LoginActivity,
                    "Error: ${e.message}",
                    Toast.LENGTH_LONG
                ).show()
            } finally {
                binding.btnLogin.isEnabled = true
                binding.progressBar.visibility = android.view.View.GONE
            }
        }
    }
    
    private fun navigateToNextScreen() {
        if (prefsManager.isLocationPermissionGranted()) {
            startActivity(Intent(this, MainTrackingActivity::class.java))
        } else {
            startActivity(Intent(this, LocationPermissionActivity::class.java))
        }
        finish()
    }
}
