package com.livelocationtracker.network

import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

object RetrofitClient {
    // Change this to your backend server URL
    // For local testing: "http://10.0.2.2:3000" (Android emulator)
    // For real device: "http://YOUR_IP_ADDRESS:3000" (e.g., "http://192.168.1.100:3000")
    // For production: "https://yourdomain.com"
    private const val BASE_URL = "http://192.168.2.100:3000/"
    
    private val loggingInterceptor = HttpLoggingInterceptor().apply {
        level = HttpLoggingInterceptor.Level.BODY
    }
    
    private val okHttpClient = OkHttpClient.Builder()
        .addInterceptor(loggingInterceptor)
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .writeTimeout(30, TimeUnit.SECONDS)
        .build()
    
    private val retrofit = Retrofit.Builder()
        .baseUrl(BASE_URL)
        .client(okHttpClient)
        .addConverterFactory(GsonConverterFactory.create())
        .build()
    
    val apiService: ApiService = retrofit.create(ApiService::class.java)
    
    // Method to update base URL dynamically
    fun updateBaseUrl(newBaseUrl: String) {
        // This would require recreating retrofit instance
        // For now, update BASE_URL constant above
    }
}
