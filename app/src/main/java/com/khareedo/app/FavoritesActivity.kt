package com.khareedo.app

import android.os.Bundle
import android.util.Log
import android.view.View
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.GridLayoutManager
import com.google.android.material.snackbar.Snackbar
import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.firestore.FirebaseFirestore
import com.khareedo.app.adapter.ProductAdapter
import com.khareedo.app.databinding.ActivityFavoritesBinding
import com.khareedo.app.model.Product

class FavoritesActivity : AppCompatActivity() {

    private lateinit var binding: ActivityFavoritesBinding
    private lateinit var adapter: ProductAdapter

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityFavoritesBinding.inflate(layoutInflater)
        setContentView(binding.root)

        setSupportActionBar(binding.toolbar)
        supportActionBar?.setDisplayHomeAsUpEnabled(true)
        binding.toolbar.setNavigationOnClickListener { finish() }

        // Match the main screen's 2-column grid
        binding.favoritesRecyclerView.layoutManager = GridLayoutManager(this, 2)
        adapter = ProductAdapter(
            products = emptyList(),
            favoriteIds = emptySet(),
            onFavoriteClick = { product, add -> if (!add) removeFavorite(product) }
        )
        binding.favoritesRecyclerView.adapter = adapter

        loadFavorites()
    }

    private fun loadFavorites() {
        val uid = FirebaseAuth.getInstance().currentUser?.uid
        if (uid == null) {
            Snackbar.make(binding.root, getString(R.string.sign_in_required), Snackbar.LENGTH_LONG).show()
            finish()
            return
        }

        binding.progressBar.visibility = View.VISIBLE
        binding.emptyText.visibility = View.GONE

        FirebaseFirestore.getInstance()
            .collection("favorites").document(uid).collection("items")
            .get()
            .addOnSuccessListener { favSnapshot ->
                val productIds = favSnapshot.documents.mapNotNull { it.getString("productId") }
                if (productIds.isEmpty()) {
                    binding.progressBar.visibility = View.GONE
                    binding.emptyText.visibility = View.VISIBLE
                    adapter.updateProducts(emptyList(), emptySet())
                    return@addOnSuccessListener
                }

                FirebaseFirestore.getInstance().collection("products").get()
                    .addOnSuccessListener { prodSnapshot ->
                        val allProducts = prodSnapshot.documents.mapNotNull { doc ->
                            doc.toObject(Product::class.java)?.copy(id = doc.id)
                        }
                        val favorites = allProducts.filter { it.id in productIds }
                        adapter.updateProducts(favorites, productIds.toSet())
                        binding.progressBar.visibility = View.GONE
                        binding.emptyText.visibility = if (favorites.isEmpty()) View.VISIBLE else View.GONE
                    }
                    .addOnFailureListener { e ->
                        handleError(e)
                        binding.progressBar.visibility = View.GONE
                    }
            }
            .addOnFailureListener { e ->
                handleError(e)
                binding.progressBar.visibility = View.GONE
            }
    }

    private fun removeFavorite(product: Product) {
        val uid = FirebaseAuth.getInstance().currentUser?.uid ?: return
        FirebaseFirestore.getInstance()
            .collection("favorites").document(uid).collection("items")
            .whereEqualTo("productId", product.id).get()
            .addOnSuccessListener { docs ->
                docs.documents.forEach { it.reference.delete() }
                loadFavorites()
                Toast.makeText(this, getString(R.string.remove_from_favorites), Toast.LENGTH_SHORT).show()
            }
            .addOnFailureListener { handleError(it) }
    }

    private fun handleError(e: Exception) {
        Log.e(TAG, "Error: ${e.message}", e)
        Snackbar.make(binding.root, e.localizedMessage ?: getString(R.string.error_generic), Snackbar.LENGTH_LONG).show()
    }

    companion object {
        private const val TAG = "FavoritesActivity"
    }
}
