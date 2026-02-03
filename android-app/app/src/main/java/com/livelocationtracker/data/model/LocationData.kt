package com.livelocationtracker.data.model

data class LocationData(
    val latitude: Double,
    val longitude: Double,
    val timestamp: Long,
    val accuracy: Float? = null,
    val speed: Float? = null
)

data class LocationUpdateRequest(
    val userId: String,
    val latitude: Double,
    val longitude: Double,
    val timestamp: Long,
    val accuracy: Float? = null,
    val speed: Float? = null
)

data class LocationResponse(
    val success: Boolean,
    val message: String
)
