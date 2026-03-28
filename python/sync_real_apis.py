"""
Khareedo - Sync from REAL stores: Amazon, eBay, AliExpress
Uses RapidAPI (one account, one key for all 3)

Services:
  1. Amazon    - real-time-amazon-data.p.rapidapi.com      - GET /search
  2. eBay      - ebay-average-selling-price.p.rapidapi.com - POST /findCompletedItems
  3. AliExpress - ali-express1.p.rapidapi.com               - GET /products/search (primary)
     AliExpress - aliexpress-business-api.p.rapidapi.com   - GET /getcoupons.php (fallback)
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

# ========== RAPIDAPI KEY (same key works for Amazon, eBay, AliExpress) ==========
RAPIDAPI_KEY = os.environ.get("RAPIDAPI_KEY", "a38f6f2fecmsh438973dce5056a5p1da2b2jsnf6dfd36633ca")

# Search terms to fetch products
SEARCH_TERMS = ["phone", "laptop", "headphones", "shoes", "watch"]

PKR_RATE = 280  # USD to PKR


def fetch_amazon(query: str) -> list:
    """Fetch from Amazon via RapidAPI Real-Time Amazon Data."""
    if not RAPIDAPI_KEY:
        return []
    url = "https://real-time-amazon-data.p.rapidapi.com/search"
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": "real-time-amazon-data.p.rapidapi.com",
    }
    params = {"query": query, "page": "1", "country": "US"}
    try:
        r = requests.get(url, headers=headers, params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
        if data.get("status") != "OK":
            return []
        items = data.get("data", {}).get("products", []) or data.get("data", [])
        if not isinstance(items, list):
            return []
        products = []
        for p in items[:10]:
            title = p.get("title") or p.get("product_title", "")
            price = p.get("price", {}).get("current_price") or p.get("price") or p.get("current_price", 0)
            if isinstance(price, str):
                price = float(price.replace("$", "").replace(",", "") or 0)
            img = p.get("product_photo") or p.get("thumbnail") or p.get("image", "")
            url_link = p.get("product_url") or p.get("url", "https://amazon.com")
            if title:
                products.append({
                    "name": title[:200],
                    "category": "Electronics",
                    "imageUrl": img,
                    "price_usd": float(price),
                    "url": url_link,
                    "store": "Amazon",
                })
        return products
    except Exception as e:
        print(f"  Amazon error: {e}")
        return []


def fetch_ebay(query: str) -> list:
    """Fetch from eBay via RapidAPI eBay Average Selling Price (findCompletedItems)."""
    if not RAPIDAPI_KEY:
        return []
    api_url = "https://ebay-average-selling-price.p.rapidapi.com/findCompletedItems"
    headers = {
        "Content-Type": "application/json",
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": "ebay-average-selling-price.p.rapidapi.com",
    }
    body = {
        "keywords": query,
        "max_search_results": "50",
        "remove_outliers": "true",
        "site_id": "0",
    }
    try:
        r = requests.post(api_url, headers=headers, json=body, timeout=15)
        r.raise_for_status()
        data = r.json()
        items = (
            data.get("searchResult", {}).get("item", [])
            or data.get("items", [])
            or data.get("data", [])
            or (data if isinstance(data, list) else [])
        )
        if not isinstance(items, list):
            items = [items] if items else []
        products = []
        for p in items[:10]:
            title = p.get("title") or p.get("name", "")
            price = p.get("sellingStatus", {}).get("currentPrice", {}).get("value")
            if price is None:
                price = p.get("price") or p.get("currentPrice", 0)
            if isinstance(price, dict):
                price = price.get("value", 0)
            img = p.get("galleryURL") or p.get("pictureURLSuperSize") or p.get("image", "")
            if isinstance(img, dict):
                img = img.get("imageUrl", "")
            url_link = p.get("viewItemURL") or p.get("itemWebUrl") or p.get("url", "https://ebay.com")
            if title:
                products.append({
                    "name": str(title)[:200],
                    "category": "Electronics",
                    "imageUrl": img or "",
                    "price_usd": float(price),
                    "url": url_link,
                    "store": "eBay",
                })
        return products
    except Exception as e:
        print(f"  eBay error: {e}")
        return []


def fetch_aliexpress(query: str) -> list:
    """Fetch from AliExpress - tries Ali Express API (product search) first, then Business API (coupons)."""
    products = _fetch_aliexpress_products(query)
    if not products:
        products = _fetch_aliexpress_coupons(query)
    return products


def _fetch_aliexpress_products(query: str) -> list:
    """Ali Express API - product search (ali-express1.p.rapidapi.com)."""
    if not RAPIDAPI_KEY:
        return []
    url = "https://ali-express1.p.rapidapi.com/products/search"
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": "ali-express1.p.rapidapi.com",
    }
    params = {"keyword": query, "page": "1"}
    try:
        r = requests.get(url, headers=headers, params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
        items = data.get("products", []) or data.get("data", []) or (data if isinstance(data, list) else [])
        products = []
        for p in items[:10]:
            title = p.get("title") or p.get("product_title", "")
            price = p.get("sale_price") or p.get("price") or p.get("target_sale_price", 0)
            img = p.get("product_main_image_url") or p.get("image", "")
            url_link = p.get("product_detail_url") or p.get("url", "https://aliexpress.com")
            if title:
                products.append({
                    "name": str(title)[:200],
                    "category": "Electronics",
                    "imageUrl": img or "",
                    "price_usd": float(price),
                    "url": url_link,
                    "store": "AliExpress",
                })
        return products
    except Exception as e:
        print(f"  AliExpress products error: {e}")
        return []


def _fetch_aliexpress_coupons(query: str) -> list:
    """AliExpress Business API - getcoupons (aliexpress-business-api.p.rapidapi.com)."""
    if not RAPIDAPI_KEY:
        return []
    url = "https://aliexpress-business-api.p.rapidapi.com/getcoupons.php"
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": "aliexpress-business-api.p.rapidapi.com",
    }
    try:
        r = requests.get(url, headers=headers, timeout=15)
        r.raise_for_status()
        data = r.json()
        items = data.get("coupons", []) or data.get("data", []) or (data if isinstance(data, list) else [])
        if not isinstance(items, list):
            items = [items] if items else []
        products = []
        for c in items[:10]:
            title = c.get("title") or c.get("product_title") or c.get("name") or c.get("description", "")
            if not title and c.get("coupon_code"):
                title = f"AliExpress Coupon: {c.get('coupon_code', '')[:20]}"
            price = c.get("sale_price") or c.get("price") or c.get("discount_value") or 0
            if isinstance(price, str):
                price = float(price.replace("$", "").replace("%", "").replace(",", "") or 0)
            img = c.get("image") or c.get("product_image", "")
            url_link = c.get("url") or c.get("product_url") or c.get("link", "https://aliexpress.com")
            if title:
                products.append({
                    "name": str(title)[:200],
                    "category": "Electronics",
                    "imageUrl": img or "",
                    "price_usd": float(price) if price else 0,
                    "url": url_link,
                    "store": "AliExpress",
                })
        return products
    except Exception as e:
        print(f"  AliExpress coupons error: {e}")
        return []


def to_firestore_product(p: dict) -> dict:
    """Convert to Firestore format."""
    price_pkr = round(p["price_usd"] * PKR_RATE)
    return {
        "name": p["name"],
        "category": p.get("category", ""),
        "imageUrl": p.get("imageUrl", ""),
        "prices": [
            {"vendor": p["store"], "price": price_pkr, "url": p.get("url", ""), "inStock": True},
        ],
        "lastUpdated": int(time.time() * 1000),
    }


def merge_by_name(products: list) -> list:
    """Merge products with same name from different stores."""
    by_name = {}
    for p in products:
        name = p["name"].strip().lower()[:100]
        if not name:
            continue
        if name in by_name:
            existing = by_name[name]
            existing["prices"].extend(p["prices"])
        else:
            by_name[name] = p.copy()
    return list(by_name.values())


def push_to_firebase(products: list) -> bool:
    """Push to Firestore."""
    if not FIREBASE_AVAILABLE:
        return False
    script_dir = os.path.dirname(__file__)
    key_path = os.path.join(script_dir, "serviceAccountKey.json")
    if not os.path.exists(key_path):
        for f in os.listdir(script_dir):
            if f.endswith(".json") and "firebase-adminsdk" in f:
                key_path = os.path.join(script_dir, f)
                break
    if not os.path.exists(key_path):
        print("Missing serviceAccountKey.json")
        return False
    cred = credentials.Certificate(key_path)
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)
    db = firestore.client()
    col = db.collection("products")
    for doc in col.stream():
        doc.reference.delete()
    for p in products:
        col.add(p)
    return True


def main():
    if not RAPIDAPI_KEY:
        print("=" * 50)
        print("Add your RapidAPI key to sync_real_apis.py")
        print("Or set: RAPIDAPI_KEY=your-key python sync_real_apis.py")
        print("See REAL_APIS_SETUP.md for steps.")
        print("=" * 50)
        return

    print("Khareedo - Syncing from Amazon, eBay, AliExpress...")
    all_products = []
    for term in SEARCH_TERMS:
        print(f"\nSearching '{term}'...")
        for store_name, fetcher in [("Amazon", fetch_amazon), ("eBay", fetch_ebay), ("AliExpress", fetch_aliexpress)]:
            print(f"  {store_name}...", end=" ")
            items = fetcher(term)
            for item in items:
                all_products.append(to_firestore_product(item))
            print(f"{len(items)} products")

    merged = merge_by_name(all_products)
    print(f"\nTotal unique products: {len(merged)}")

    if not merged:
        print("No products. Check your API key and subscriptions.")
        return

    if push_to_firebase(merged):
        print("Done. Refresh your Android app.")
    else:
        with open(os.path.join(os.path.dirname(__file__), "real_products.json"), "w", encoding="utf-8") as f:
            json.dump({"products": merged}, f, indent=2)
        print("Saved to real_products.json (Firebase not configured)")


if __name__ == "__main__":
    main()
