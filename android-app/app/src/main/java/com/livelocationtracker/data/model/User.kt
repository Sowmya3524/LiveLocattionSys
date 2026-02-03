package com.livelocationtracker.data.model

data class User(
    val id: String,
    val email: String,
    val token: String? = null
)
