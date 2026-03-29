<<<<<<< HEAD
# Khareedo Farokhat — Pakistan Price Comparison App

A native Android app that helps Pakistani shoppers compare product prices across multiple online stores (Daraz, Telemart, Shophive, iShopping.pk, HomeShopping) in one place.

## Features

- Browse 35+ real Pakistani products across 9 categories
- Compare prices from multiple vendors side by side
- Filter by category (Smartphones, Laptops, TVs, Audio, etc.)
- Sort by price (low to high, high to low) or name
- Search products by name or category
- Save favourites synced to your account
- Tap any vendor to open their product page directly

## Screenshots

| Home Screen | Product Detail | Favourites |
|-------------|---------------|------------|
| Grid view with price comparison | All vendor prices ranked | Your saved products |

## Tech Stack

- **Language:** Kotlin
- **UI:** Material Design 3, ViewBinding
- **Backend:** Firebase Firestore + Anonymous Auth
- **Image Loading:** Glide 4.16.0
- **Architecture:** Single-activity + multiple activities

## Setup

### 1. Firebase Configuration (Required)

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a project and add Android app with package `com.khareedo.app`
3. Download `google-services.json`
4. Place it at `app/google-services.json`

> Without this file the build will fail.

### 2. Sync Products to Firestore

```bash
cd python
pip install firebase-admin
# Place your Firebase service account key as serviceAccountKey.json
python sync_real_products.py
```

### 3. Build and Run

Open the project in **Android Studio**, connect a device or start an emulator, then click **Run**.

Or from terminal:

```bash
cd KhareedoApp
gradlew.bat assembleDebug
```

## Project Structure

```
KhareedoApp/
├── app/src/main/
│   ├── java/com/khareedo/app/
│   │   ├── MainActivity.kt          # Home screen: grid, search, filters
│   │   ├── ProductDetailActivity.kt # Single product with all vendor prices
│   │   ├── FavoritesActivity.kt     # Saved favourites
│   │   ├── adapter/
│   │   │   └── ProductAdapter.kt    # RecyclerView adapter
│   │   └── model/
│   │       └── Product.kt           # Data model
│   └── res/
│       ├── layout/                  # XML layouts
│       ├── drawable/                # Icons and shapes
│       ├── color/                   # Color state lists
│       ├── menu/                    # Bottom navigation menu
│       └── values/                  # Strings, colors, themes
├── python/
│   ├── sync_real_products.py        # 35 real products with PKR prices
│   └── sync_to_firebase.py          # Firebase upload script
└── google-services.json             # NOT committed (add your own)
```

## Firestore Structure

```
products/{productId}
  name: "Samsung Galaxy A55"
  category: "Smartphones"
  imageUrl: "https://..."
  prices: {
    "Daraz":       { price: 89999, url: "https://..." },
    "Telemart":    { price: 91500, url: "https://..." },
    ...
  }

favorites/{uid}/items/{itemId}
  productId: "abc123"
  productName: "Samsung Galaxy A55"
  addedAt: 1234567890
```

## Requirements

- Android Studio (Hedgehog or newer)
- JDK 17
- Firebase project with Firestore and Anonymous Auth enabled
- Python 3.8+ (for data sync only)

## Developer

**Umar Inam Asghar**
GitHub: [@Umar-beep2083](https://github.com/Umar-beep2083)
=======
# Khareedo
>>>>>>> 059c5db236cc9142c0f4d02f932b662c55a85f25
