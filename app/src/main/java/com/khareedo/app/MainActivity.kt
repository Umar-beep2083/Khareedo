package com.khareedo.app

import android.content.Intent
import android.os.Bundle
import android.text.Editable
import android.text.TextWatcher
import android.util.Log
import android.view.View
import android.widget.AdapterView
import android.widget.ArrayAdapter
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.GridLayoutManager
import com.google.android.material.chip.Chip
import com.google.android.material.snackbar.Snackbar
import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.firestore.FirebaseFirestore
import com.khareedo.app.adapter.ProductAdapter
import com.khareedo.app.databinding.ActivityMainBinding
import com.khareedo.app.model.Product

class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private lateinit var adapter: ProductAdapter
    private var favoriteIds = mutableSetOf<String>()
    private var allProducts = listOf<Product>()
    private var selectedCategory = ""
    private var sortOrder = SORT_PRICE_LOW

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        setupRecyclerView()
        setupSearch()
        setupSortSpinner()
        setupBottomNavigation()
        setupFavoritesButton()

        loadProducts()

        FirebaseAuth.getInstance().signInAnonymously()
            .addOnSuccessListener { loadFavorites() }
            .addOnFailureListener { e -> Log.e(TAG, "Auth failed", e) }
    }

    private fun setupRecyclerView() {
        adapter = ProductAdapter(
            products = emptyList(),
            favoriteIds = favoriteIds,
            onFavoriteClick = { product, add -> toggleFavorite(product, add) }
        )
        binding.productsRecyclerView.layoutManager = GridLayoutManager(this, 2)
        binding.productsRecyclerView.adapter = adapter
    }

    private fun setupSearch() {
        binding.searchEditText.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {}
            override fun afterTextChanged(s: Editable?) { applyFilters() }
        })
    }

    private fun setupSortSpinner() {
        val sortOptions = arrayOf(
            getString(R.string.sort_price_low),
            getString(R.string.sort_price_high),
            getString(R.string.sort_name)
        )
        binding.sortSpinner.adapter = ArrayAdapter(this, R.layout.spinner_item, sortOptions).also {
            it.setDropDownViewResource(R.layout.spinner_item)
        }
        binding.sortSpinner.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
            override fun onItemSelected(parent: AdapterView<*>?, view: View?, pos: Int, id: Long) {
                sortOrder = when (pos) { 0 -> SORT_PRICE_LOW; 1 -> SORT_PRICE_HIGH; else -> SORT_NAME }
                applyFilters()
            }
            override fun onNothingSelected(parent: AdapterView<*>?) {}
        }
    }

    private fun setupBottomNavigation() {
        binding.bottomNavigation.selectedItemId = R.id.nav_home
        binding.bottomNavigation.setOnItemSelectedListener { item ->
            when (item.itemId) {
                R.id.nav_home -> {
                    // Already on home — scroll to top
                    true
                }
                R.id.nav_search -> {
                    binding.searchEditText.requestFocus()
                    true
                }
                R.id.nav_favorites -> {
                    startActivity(Intent(this, FavoritesActivity::class.java))
                    binding.bottomNavigation.selectedItemId = R.id.nav_home
                    true
                }
                else -> false
            }
        }
    }

    private fun setupFavoritesButton() {
        binding.favoritesButton.setOnClickListener {
            startActivity(Intent(this, FavoritesActivity::class.java))
        }
    }

    private fun loadProducts() {
        binding.progressBar.visibility = View.VISIBLE
        binding.emptyText.visibility = View.GONE
        binding.resultCountText.text = getString(R.string.loading)

        FirebaseFirestore.getInstance().collection("products").get()
            .addOnSuccessListener { snapshot ->
                val list = snapshot.toObjects(Product::class.java).mapIndexed { i, p ->
                    p.copy(id = snapshot.documents[i].id)
                }
                allProducts = list
                buildCategoryChips(list)
                applyFilters()
                binding.progressBar.visibility = View.GONE
            }
            .addOnFailureListener { e ->
                Log.e(TAG, "Firestore error", e)
                binding.progressBar.visibility = View.GONE
                val msg = if (e.message?.contains("network", ignoreCase = true) == true)
                    getString(R.string.error_no_internet) else getString(R.string.error_generic)
                Snackbar.make(binding.root, msg, Snackbar.LENGTH_LONG).show()
            }
    }

    private fun buildCategoryChips(products: List<Product>) {
        binding.categoryChipGroup.removeAllViews()

        // "All" chip
        val allChip = createChip(getString(R.string.all_categories), true)
        binding.categoryChipGroup.addView(allChip)

        // One chip per category
        products.map { it.category }.filter { it.isNotBlank() }.distinct().sorted().forEach { cat ->
            binding.categoryChipGroup.addView(createChip(cat, false))
        }

        binding.categoryChipGroup.setOnCheckedStateChangeListener { group, checkedIds ->
            val chipId = checkedIds.firstOrNull() ?: return@setOnCheckedStateChangeListener
            val chip = group.findViewById<Chip>(chipId)
            val label = chip?.text?.toString() ?: ""
            selectedCategory = if (label == getString(R.string.all_categories)) "" else label
            applyFilters()
        }
    }

    private fun createChip(label: String, checked: Boolean): Chip {
        return Chip(this).apply {
            text = label
            isCheckable = true
            isChecked = checked
            setTextColor(context.getColorStateList(R.color.chip_text_color))
            chipBackgroundColor = context.getColorStateList(R.color.chip_background_color)
            chipStrokeWidth = 0f
            textSize = 13f
            chipMinHeight = 36f
        }
    }

    private fun applyFilters() {
        val query = binding.searchEditText.text?.toString()?.trim()?.lowercase() ?: ""
        var filtered = allProducts

        if (query.isNotEmpty()) {
            filtered = filtered.filter {
                it.name.lowercase().contains(query) || it.category.lowercase().contains(query)
            }
        }
        if (selectedCategory.isNotEmpty()) {
            filtered = filtered.filter { it.category == selectedCategory }
        }
        filtered = when (sortOrder) {
            SORT_PRICE_LOW -> filtered.sortedBy {
                it.getVendorPrices().minOfOrNull { vp -> vp.price } ?: Double.MAX_VALUE
            }
            SORT_PRICE_HIGH -> filtered.sortedByDescending {
                it.getVendorPrices().maxOfOrNull { vp -> vp.price } ?: 0.0
            }
            else -> filtered.sortedBy { it.name.lowercase() }
        }

        adapter.updateProducts(filtered, favoriteIds)
        binding.resultCountText.text = "${filtered.size} product${if (filtered.size != 1) "s" else ""}"
        binding.emptyText.visibility = if (filtered.isEmpty()) View.VISIBLE else View.GONE
    }

    private fun loadFavorites() {
        val uid = FirebaseAuth.getInstance().currentUser?.uid ?: return
        FirebaseFirestore.getInstance()
            .collection("favorites").document(uid).collection("items")
            .get()
            .addOnSuccessListener { snapshot ->
                favoriteIds = snapshot.documents
                    .map { it.getString("productId") ?: "" }.toMutableSet()
                applyFilters()
            }
    }

    private fun toggleFavorite(product: Product, add: Boolean) {
        val uid = FirebaseAuth.getInstance().currentUser?.uid
        if (uid == null) {
            Snackbar.make(binding.root, getString(R.string.sign_in_required), Snackbar.LENGTH_SHORT).show()
            return
        }
        val itemsRef = FirebaseFirestore.getInstance()
            .collection("favorites").document(uid).collection("items")

        if (add) {
            itemsRef.add(hashMapOf("productId" to product.id, "productName" to product.name,
                "addedAt" to System.currentTimeMillis()))
                .addOnSuccessListener {
                    favoriteIds.add(product.id)
                    applyFilters()
                    Snackbar.make(binding.root, getString(R.string.added_to_favorites), Snackbar.LENGTH_SHORT).show()
                }
        } else {
            itemsRef.whereEqualTo("productId", product.id).get()
                .addOnSuccessListener { docs ->
                    docs.documents.forEach { it.reference.delete() }
                    favoriteIds.remove(product.id)
                    applyFilters()
                    Snackbar.make(binding.root, getString(R.string.remove_from_favorites), Snackbar.LENGTH_SHORT).show()
                }
        }
    }

    override fun onResume() {
        super.onResume()
        loadFavorites()
    }

    companion object {
        private const val TAG = "MainActivity"
        private const val SORT_PRICE_LOW = 0
        private const val SORT_PRICE_HIGH = 1
        private const val SORT_NAME = 2
    }
}
