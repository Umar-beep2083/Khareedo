"""
Khareedo Farokhat - Sync products from FREE APIs to Firebase Firestore.
Sources: Fake Store, DummyJSON, Escuela, ReactBD
Pakistani stores simulated: Daraz, Telemart, Shophive, iShopping, HomeShopping
"""
import json
import os
import time

import requests

try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False

# 4 FREE APIs - no key required
APIS = [
    {
        "name": "Fake Store",
        "url": "https://fakestoreapi.com/products",
        "parser": lambda r: r.json(),
        "extract": lambda p: {
            "name": p.get("title", ""),
            "category": p.get("category", "").title(),
            "imageUrl": p.get("image", ""),
            "price_usd": float(p.get("price", 0)),
        },
    },
    {
        "name": "DummyJSON",
        "url": "https://dummyjson.com/products?limit=30",
        "parser": lambda r: r.json().get("products", []),
        "extract": lambda p: {
            "name": p.get("title", ""),
            "category": p.get("category", "").title(),
            "imageUrl": p.get("thumbnail", "") or (p.get("images", [""])[0] if p.get("images") else ""),
            "price_usd": float(p.get("price", 0)),
        },
    },
    {
        "name": "Escuela",
        "url": "https://api.escuelajs.co/api/v1/products?limit=30",
        "parser": lambda r: r.json(),
        "extract": lambda p: {
            "name": p.get("title", ""),
            "category": (
                p.get("category", {}).get("name", "General").title()
                if isinstance(p.get("category"), dict)
                else str(p.get("category", "General")).title()
            ),
            "imageUrl": (
                p.get("images", ["https://via.placeholder.com/150"])[0]
                if p.get("images")
                else "https://via.placeholder.com/150"
            ),
            "price_usd": float(p.get("price", 0)),
        },
    },
    {
        "name": "ReactBD",
        "url": "https://fakestoreapiserver.reactbd.org/api/products",
        "parser": lambda r: r.json().get("data", []),
        "extract": lambda p: {
            "name": p.get("title", ""),
            "category": p.get("category", "General").title(),
            "imageUrl": p.get("image", ""),
            "price_usd": float(p.get("price", 0) or p.get("discountedPrice", 0)),
        },
    },
]

PKR_RATE = 280  # USD to PKR (approximate)

# Pakistani e-commerce stores with real URLs
PAKISTANI_STORES = [
    ("Daraz",        "https://www.daraz.pk",         1.00),
    ("Telemart",     "https://www.telemart.pk",       1.05),
    ("Shophive",     "https://shophive.com",          1.08),
    ("iShopping.pk", "https://www.ishopping.pk",      0.97),
    ("HomeShopping", "https://www.homeshopping.pk",   1.03),
]


def fetch_from_api(api_config):
    """Fetch products from one API."""
    try:
        resp = requests.get(api_config["url"], timeout=15)
        resp.raise_for_status()
        raw = api_config["parser"](resp)
        products = []
        for p in raw:
            try:
                extracted = api_config["extract"](p)
                name = extracted.get("name", "").strip()
                if not name:
                    continue
                price_usd = extracted.get("price_usd", 0)
                if price_usd <= 0:
                    continue
                base_pkr = round(price_usd * PKR_RATE)
                # Build prices list from all Pakistani stores with slight variation
                prices = []
                for store_name, store_url, multiplier in PAKISTANI_STORES:
                    prices.append({
                        "vendor": store_name,
                        "price": round(base_pkr * multiplier),
                        "url": store_url,
                        "inStock": True,
                    })
                products.append({
                    "name": name,
                    "category": extracted.get("category", "General"),
                    "imageUrl": extracted.get("imageUrl", ""),
                    "prices": prices,
                    "lastUpdated": int(time.time() * 1000),
                })
            except (KeyError, TypeError, ValueError):
                continue
        return products
    except Exception as e:
        print(f"  WARNING: {api_config['name']} failed: {e}")
        return []


def merge_products(all_products):
    """Merge products with the same name — combine prices from different sources."""
    by_name = {}
    for p in all_products:
        key = p["name"].strip().lower()
        if not key:
            continue
        if key not in by_name:
            by_name[key] = p.copy()
        else:
            existing = by_name[key]
            # Prefer a product with an image
            if p.get("imageUrl") and not existing.get("imageUrl"):
                existing["imageUrl"] = p["imageUrl"]
    return list(by_name.values())


def fetch_all_products():
    """Fetch from all APIs and merge."""
    all_products = []
    for api in APIS:
        print(f"  Fetching from {api['name']}...")
        products = fetch_from_api(api)
        all_products.extend(products)
        print(f"    Got {len(products)} products")
    merged = merge_products(all_products)
    print(f"  Total unique products: {len(merged)}")
    return merged


def push_to_firebase(products):
    """Push products to Firestore in batches."""
    if not FIREBASE_AVAILABLE:
        print("firebase-admin not installed. Run: pip install firebase-admin requests")
        return False

    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Auto-detect service account key
    key_path = os.path.join(script_dir, "serviceAccountKey.json")
    if not os.path.exists(key_path):
        for f in os.listdir(script_dir):
            if f.endswith(".json") and ("firebase-adminsdk" in f or "adminsdk" in f):
                key_path = os.path.join(script_dir, f)
                break

    if not os.path.exists(key_path):
        print(f"ERROR: Firebase service account key not found in {script_dir}")
        print("  Rename your key file to 'serviceAccountKey.json' and place it in the python/ folder.")
        return False

    cred = credentials.Certificate(key_path)
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)

    db = firestore.client()
    col = db.collection("products")

    # Delete existing products
    print("  Clearing old products...")
    for doc in col.stream():
        doc.reference.delete()

    # Upload in batches of 400 (Firestore batch limit is 500)
    batch_size = 400
    total = 0
    for i in range(0, len(products), batch_size):
        batch = db.batch()
        for p in products[i: i + batch_size]:
            ref = col.document()
            batch.set(ref, p)
        batch.commit()
        total += len(products[i: i + batch_size])
        print(f"  Uploaded {total}/{len(products)} products...")

    print(f"Done. {len(products)} products pushed to Firestore.")
    return True


def save_json_backup(products, path="fake_data.json"):
    """Save products to a local JSON file as backup."""
    filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), path)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump({"products": products, "count": len(products)}, f, indent=2, ensure_ascii=False)
    print(f"  Saved backup to {filepath}")


def main():
    print("=" * 50)
    print("  Khareedo Farokhat — Product Sync")
    print("=" * 50)
    print("\nStep 1: Fetching products from APIs...")
    products = fetch_all_products()

    if not products:
        print("ERROR: No products fetched. Check your internet connection.")
        return

    print(f"\nStep 2: Pushing {len(products)} products to Firebase...")
    success = push_to_firebase(products)

    if success:
        print("\nSync complete! Open the Android app to see products.")
    else:
        print("\nFirebase not configured — saving to JSON backup instead.")
        save_json_backup(products)
        print("Add your serviceAccountKey.json to the python/ folder and re-run.")

    print("=" * 50)


if __name__ == "__main__":
    main()
