package com.livelocationtracker.network

import com.livelocationtracker.data.model.*
import retrofit2.Response
import retrofit2.http.*

interface ApiService {
    
    @POST("api/auth/signup")
    suspend fun signUp(@Body request: SignUpRequest): Response<AuthResponse>
    
    @POST("api/auth/login")
    suspend fun login(@Body request: LoginRequest): Response<AuthResponse>
    
    @POST("api/location/update")
    suspend fun updateLocation(
        @Header("Authorization") token: String,
        @Body request: LocationUpdateRequest
    ): Response<LocationResponse>
    
    @GET("api/location/path/{userId}")
    suspend fun getLocationPath(
        @Header("Authorization") token: String,
        @Path("userId") userId: String
    ): Response<List<LocationData>>
}
