package com.khareedo.app

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.view.MenuItem
import android.view.View
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import com.bumptech.glide.Glide
import com.bumptech.glide.load.resource.drawable.DrawableTransitionOptions
import com.google.android.material.button.MaterialButton
import com.google.android.material.snackbar.Snackbar
import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.firestore.FirebaseFirestore
import com.khareedo.app.databinding.ActivityProductDetailBinding
import com.khareedo.app.model.Product

class ProductDetailActivity : AppCompatActivity() {

    private lateinit var binding: ActivityProductDetailBinding
    private var product: Product? = null
    private var isFavorite = false
    private val db = FirebaseFirestore.getInstance()
    private val auth = FirebaseAuth.getInstance()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityProductDetailBinding.inflate(layoutInflater)
        setContentView(binding.root)

        setSupportActionBar(binding.toolbar)
        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        supportActionBar?.title = ""

        val productId = intent.getStringExtra(EXTRA_PRODUCT_ID) ?: run {
            finish()
            return
        }

        loadProduct(productId)
    }

    private fun loadProduct(productId: String) {
        binding.progressBar.visibility = View.VISIBLE
        binding.contentLayout.visibility = View.GONE

        db.collection("products").document(productId).get()
            .addOnSuccessListener { doc ->
                val p = doc.toObject(Product::class.java)?.copy(id = doc.id)
                if (p == null) {
                    binding.progressBar.visibility = View.GONE
                    finish()
                    return@addOnSuccessListener
                }
                product = p
                checkIfFavorite(productId)
                displayProduct(p)
                binding.progressBar.visibility = View.GONE
                binding.contentLayout.visibility = View.VISIBLE
            }
            .addOnFailureListener {
                binding.progressBar.visibility = View.GONE
                Snackbar.make(binding.root, getString(R.string.error_generic), Snackbar.LENGTH_LONG).show()
                finish()
            }
    }

    private fun checkIfFavorite(productId: String) {
        val uid = auth.currentUser?.uid ?: return
        db.collection("favorites").document(uid).collection("items")
            .whereEqualTo("productId", productId).get()
            .addOnSuccessListener { docs ->
                isFavorite = !docs.isEmpty
                updateFavoriteIcon()
            }
    }

    private fun displayProduct(p: Product) {
        supportActionBar?.title = p.name

        binding.productCategory.text = p.category.ifEmpty { "General" }
        binding.productName.text = p.name

        Glide.with(this)
            .load(p.imageUrl)
            .placeholder(android.R.color.darker_gray)
            .error(android.R.color.darker_gray)
            .transition(DrawableTransitionOptions.withCrossFade())
            .centerCrop()
            .into(binding.productImage)

        val prices = p.getVendorPrices().sortedBy { it.price }

        if (prices.isNotEmpty()) {
            val best = prices.first()
            binding.bestPriceValue.text = "Rs ${String.format("%,.0f", best.price)}"
            binding.bestPriceVendor.text = getString(R.string.at_vendor, best.vendor)
            binding.bestPriceBuyButton.setOnClickListener { openUrl(best.url) }
        } else {
            binding.bestPriceValue.text = getString(R.string.no_prices)
            binding.bestPriceVendor.text = ""
            binding.bestPriceBuyButton.visibility = View.GONE
        }

        binding.vendorPricesContainer.removeAllViews()
        prices.forEach { vp ->
            val btn = layoutInflater.inflate(
                R.layout.item_vendor_price, binding.vendorPricesContainer, false
            ) as MaterialButton
            btn.text = "${vp.vendor}   —   Rs ${String.format("%,.0f", vp.price)}"
            btn.setOnClickListener { openUrl(vp.url) }
            binding.vendorPricesContainer.addView(btn)
        }

        binding.favoriteButton.setOnClickListener { toggleFavorite() }
        updateFavoriteIcon()
    }

    private fun toggleFavorite() {
        val uid = auth.currentUser?.uid
        if (uid == null) {
            Toast.makeText(this, getString(R.string.sign_in_required), Toast.LENGTH_SHORT).show()
            return
        }
        val p = product ?: return
        val itemsRef = db.collection("favorites").document(uid).collection("items")

        if (isFavorite) {
            itemsRef.whereEqualTo("productId", p.id).get()
                .addOnSuccessListener { docs ->
                    docs.documents.forEach { it.reference.delete() }
                    isFavorite = false
                    updateFavoriteIcon()
                    Toast.makeText(this, getString(R.string.remove_from_favorites), Toast.LENGTH_SHORT).show()
                }
                .addOnFailureListener {
                    Snackbar.make(binding.root, getString(R.string.error_generic), Snackbar.LENGTH_SHORT).show()
                }
        } else {
            val fav = hashMapOf(
                "productId" to p.id,
                "productName" to p.name,
                "addedAt" to System.currentTimeMillis()
            )
            itemsRef.add(fav)
                .addOnSuccessListener {
                    isFavorite = true
                    updateFavoriteIcon()
                    Toast.makeText(this, getString(R.string.add_to_favorites), Toast.LENGTH_SHORT).show()
                }
                .addOnFailureListener {
                    Snackbar.make(binding.root, getString(R.string.error_generic), Snackbar.LENGTH_SHORT).show()
                }
        }
    }

    private fun updateFavoriteIcon() {
        binding.favoriteButton.setImageResource(
            if (isFavorite) android.R.drawable.star_big_on else android.R.drawable.star_big_off
        )
    }

    private fun openUrl(url: String) {
        if (url.isBlank()) return
        try {
            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
        } catch (e: Exception) {
            Snackbar.make(binding.root, getString(R.string.error_generic), Snackbar.LENGTH_SHORT).show()
        }
    }

    override fun onOptionsItemSelected(item: MenuItem): Boolean {
        if (item.itemId == android.R.id.home) {
            finish()
            return true
        }
        return super.onOptionsItemSelected(item)
    }

    companion object {
        const val EXTRA_PRODUCT_ID = "product_id"
    }
}
