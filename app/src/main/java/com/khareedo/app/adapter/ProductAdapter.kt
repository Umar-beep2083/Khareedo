package com.khareedo.app.adapter

import android.content.Intent
import android.net.Uri
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.ImageButton
import android.widget.ImageView
import android.widget.TextView
import androidx.recyclerview.widget.RecyclerView
import com.bumptech.glide.Glide
import com.bumptech.glide.load.resource.drawable.DrawableTransitionOptions
import com.khareedo.app.ProductDetailActivity
import com.khareedo.app.R
import com.khareedo.app.model.Product

class ProductAdapter(
    private var products: List<Product>,
    private var favoriteIds: Set<String>,
    private val onFavoriteClick: (Product, Boolean) -> Unit
) : RecyclerView.Adapter<ProductAdapter.ViewHolder>() {

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): ViewHolder {
        val view = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_product, parent, false)
        return ViewHolder(view)
    }

    override fun onBindViewHolder(holder: ViewHolder, position: Int) {
        holder.bind(products[position], favoriteIds)
    }

    override fun getItemCount() = products.size

    fun updateProducts(newProducts: List<Product>, newFavoriteIds: Set<String>) {
        products = newProducts
        favoriteIds = newFavoriteIds
        notifyDataSetChanged()
    }

    inner class ViewHolder(itemView: View) : RecyclerView.ViewHolder(itemView) {
        private val productImage: ImageView = itemView.findViewById(R.id.productImage)
        private val productName: TextView = itemView.findViewById(R.id.productName)
        private val bestPrice: TextView = itemView.findViewById(R.id.bestPrice)
        private val vendorCount: TextView = itemView.findViewById(R.id.vendorCount)
        private val favoriteButton: ImageButton = itemView.findViewById(R.id.favoriteButton)

        fun bind(product: Product, favIds: Set<String>) {
            productName.text = product.name

            // Load image with Glide
            Glide.with(itemView.context)
                .load(product.imageUrl)
                .placeholder(android.R.color.darker_gray)
                .error(android.R.color.darker_gray)
                .transition(DrawableTransitionOptions.withCrossFade())
                .centerCrop()
                .into(productImage)

            // Show best price (lowest)
            val prices = product.getVendorPrices().sortedBy { it.price }
            if (prices.isNotEmpty()) {
                bestPrice.text = "Rs ${String.format("%,.0f", prices.first().price)}"
                vendorCount.text = "Available at ${prices.size} store${if (prices.size != 1) "s" else ""}"
            } else {
                bestPrice.text = itemView.context.getString(R.string.no_prices)
                vendorCount.text = ""
            }

            // Favorite button state
            val isFav = favIds.contains(product.id)
            favoriteButton.setImageResource(
                if (isFav) android.R.drawable.star_big_on else android.R.drawable.star_big_off
            )
            favoriteButton.contentDescription = itemView.context.getString(
                if (isFav) R.string.remove_from_favorites else R.string.add_to_favorites
            )
            favoriteButton.setOnClickListener { onFavoriteClick(product, !isFav) }

            // Open detail screen on card tap
            itemView.setOnClickListener {
                val intent = Intent(itemView.context, ProductDetailActivity::class.java)
                intent.putExtra(ProductDetailActivity.EXTRA_PRODUCT_ID, product.id)
                itemView.context.startActivity(intent)
            }
        }
    }
}
