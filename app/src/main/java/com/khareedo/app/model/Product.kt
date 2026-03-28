package com.khareedo.app.model

import com.google.firebase.firestore.DocumentId
import com.google.firebase.firestore.PropertyName

/**
 * Represents a product with prices from multiple Pakistan-based vendors.
 * Stored in Firestore "products" collection.
 */
data class Product(
    @DocumentId
    val id: String = "",
    @get:PropertyName("name") @set:PropertyName("name")
    var name: String = "",
    @get:PropertyName("category") @set:PropertyName("category")
    var category: String = "",
    @get:PropertyName("imageUrl") @set:PropertyName("imageUrl")
    var imageUrl: String = "",
    @get:PropertyName("prices") @set:PropertyName("prices")
    var prices: List<Map<String, Any>> = emptyList(),
    @get:PropertyName("lastUpdated") @set:PropertyName("lastUpdated")
    var lastUpdated: Long = 0L
) {
    fun getVendorPrices(): List<VendorPrice> = prices.map { map ->
        VendorPrice(
            vendor = (map["vendor"] as? String) ?: "",
            price = (map["price"] as? Number)?.toDouble() ?: 0.0,
            url = (map["url"] as? String) ?: "",
            inStock = (map["inStock"] as? Boolean) ?: true
        )
    }
}

/**
 * Price from a single vendor (e.g., Daraz, Amazon PK, etc.)
 */
data class VendorPrice(
    val vendor: String = "",
    val price: Double = 0.0,
    val url: String = "",
    val inStock: Boolean = true
) {
    fun toMap(): Map<String, Any> = mapOf(
        "vendor" to vendor,
        "price" to price,
        "url" to url,
        "inStock" to inStock
    )
}
