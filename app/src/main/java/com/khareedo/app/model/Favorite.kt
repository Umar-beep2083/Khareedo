package com.khareedo.app.model

import com.google.firebase.firestore.DocumentId
import com.google.firebase.firestore.PropertyName

/**
 * User's favorite product. Stored in Firestore "favorites/{userId}/items" subcollection.
 * Requires authenticated user (anonymous or email).
 */
data class Favorite(
    @DocumentId
    val id: String = "",
    @get:PropertyName("productId") @set:PropertyName("productId")
    var productId: String = "",
    @get:PropertyName("productName") @set:PropertyName("productName")
    var productName: String = "",
    @get:PropertyName("addedAt") @set:PropertyName("addedAt")
    var addedAt: Long = System.currentTimeMillis()
)
