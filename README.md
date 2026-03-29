# Khareedo Farokhat — Pakistan Price Comparison App

> Compare prices from Pakistan's top online stores — Daraz, Telemart, Shophive, iShopping.pk, HomeShopping — all in one app.

---

## What is this app?

**Khareedo Farokhat** (خریدو فروخت) is a native Android price comparison app built for Pakistani shoppers. Instead of opening 5 different websites, you search once and instantly see who is selling the cheapest — with a direct buy link to each store.

---

## Features

| Feature | Description |
|---|---|
| Price Comparison | See all vendor prices ranked from lowest to highest |
| 9 Categories | Smartphones, Laptops, TVs, Audio, Appliances, Footwear, Beauty, Tablets, Gaming |
| Search | Search by product name or category |
| Sort | Sort by price (low-high, high-low) or name (A-Z) |
| Favourites | Save products and sync across sessions |
| Direct Buy Links | Tap any vendor card to open their product page |
| 35+ Products | Real Pakistani products with actual 2024 PKR prices |

---

## Screenshots

| Home | Product Detail | Favourites |
|------|---------------|------------|
| 2-column product grid with best price badge | All vendor prices with buy buttons | Your saved products in grid view |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Kotlin |
| UI Framework | Material Design 3 |
| View Binding | AndroidX ViewBinding |
| Backend | Firebase Firestore |
| Authentication | Firebase Anonymous Auth |
| Image Loading | Glide 4.16.0 |
| Navigation | BottomNavigationView (3 tabs) |
| Data Sync | Python + Firebase Admin SDK |

---

## Getting Started

### Prerequisites

- Android Studio (Hedgehog 2023.1.1 or newer)
- JDK 17
- A Firebase project with:
  - Firestore Database enabled
  - Anonymous Authentication enabled

---

### Step 1 — Firebase Setup

1. Go to [https://console.firebase.google.com](https://console.firebase.google.com)
2. Create a new project (or open an existing one)
3. Click **Add App** → Android
4. Enter package name: `com.khareedo.app`
5. Download `google-services.json`
6. Place it inside: `KhareedoApp/app/google-services.json`

> **The app will not build without this file. It is excluded from git for security.**

---

### Step 2 — Sync Product Data to Firestore

```bash
cd python
pip install firebase-admin
```

Place your Firebase service account key (download from Firebase Console → Project Settings → Service Accounts) as:

```
python/serviceAccountKey.json
```

Then run:

```bash
python sync_real_products.py
```

This uploads 35 real products with PKR prices to your Firestore `products` collection.

---

### Step 3 — Build and Run

**Option A — Android Studio (recommended):**

1. Open Android Studio
2. File → Open → select the `KhareedoApp` folder
3. Wait for Gradle sync
4. Connect a device or start an emulator
5. Click **Run ▶**

**Option B — Command line:**

```cmd
cd KhareedoApp
gradlew.bat assembleDebug
adb install app\build\outputs\apk\debug\app-debug.apk
```

---

## Project Structure

```
KhareedoApp/
├── app/
│   ├── google-services.json          ← ADD YOUR FILE HERE (not in git)
│   └── src/main/
│       ├── AndroidManifest.xml
│       ├── java/com/khareedo/app/
│       │   ├── MainActivity.kt       ← Home: grid, search, category chips, sort
│       │   ├── ProductDetailActivity.kt ← Single product, all vendor prices
│       │   ├── FavoritesActivity.kt  ← Saved favourites grid
│       │   ├── adapter/
│       │   │   └── ProductAdapter.kt ← RecyclerView adapter with Glide
│       │   └── model/
│       │       └── Product.kt        ← Data model
│       └── res/
│           ├── layout/               ← XML screen and item layouts
│           ├── drawable/             ← Icons and shape drawables
│           ├── color/                ← Color state lists (chips, nav)
│           ├── menu/                 ← Bottom navigation menu
│           └── values/               ← Strings, colors, themes
├── python/
│   ├── sync_real_products.py         ← 35 products with real PKR prices
│   └── sync_to_firebase.py           ← Firebase batch upload script
├── build.gradle
├── settings.gradle
└── README.md
```

---

## Firestore Database Structure

```
products/
  {productId}/
    name:       "Samsung Galaxy A55"
    category:   "Smartphones"
    imageUrl:   "https://picsum.photos/seed/galaxy-a55/400/300"
    prices:
      Daraz:         { price: 89999, url: "https://daraz.pk/..." }
      Telemart:      { price: 91500, url: "https://telemart.pk/..." }
      Shophive:      { price: 88500, url: "https://shophive.com/..." }
      iShopping.pk:  { price: 90000, url: "https://ishopping.pk/..." }
      HomeShopping:  { price: 92000, url: "https://homeshopping.pk/..." }

favorites/
  {uid}/
    items/
      {itemId}/
        productId:   "abc123"
        productName: "Samsung Galaxy A55"
        addedAt:     1712000000
```

---

## Product Categories

| Category | Example Products |
|---|---|
| Smartphones | Samsung Galaxy A55, iPhone 15, Xiaomi 14T |
| Laptops | Dell Inspiron 15, HP Pavilion, Lenovo IdeaPad |
| Televisions | Samsung 55" 4K, TCL 65" QLED |
| Audio | Sony WH-1000XM5, JBL Flip 6 |
| Appliances | Haier 1.5 Ton AC, Dawlance Washing Machine |
| Footwear | Nike Air Max, Bata Casual |
| Beauty | Neutrogena SPF50, Maybelline Foundation |
| Tablets | iPad 10th Gen, Samsung Tab A9 |
| Gaming | PlayStation 5, Xbox Series S |

---

## Developer

**Umar Inam Asghar**
GitHub: [@Umar-beep2083](https://github.com/Umar-beep2083)
Repository: [github.com/Umar-beep2083/Khareedo](https://github.com/Umar-beep2083/Khareedo)

---

## License

This project is for educational purposes.
