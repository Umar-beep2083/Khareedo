"""
Khareedo - Full sync: APIs (Amazon, eBay, AliExpress) + Scraping (Daraz, Telemart, Shophive)
Runs both domains and merges into one Firestore products collection.
"""
import json
import os
import time

# API products (international)
try:
    from sync_real_apis import (
        RAPIDAPI_KEY,
        SEARCH_TERMS,
        fetch_amazon,
        fetch_ebay,
        fetch_aliexpress,
        to_firestore_product as to_firestore_api,
    )
    API_AVAILABLE = True
except ImportError:
    API_AVAILABLE = False

# Scraped products (Pakistani stores)
try:
    from sync_scraping import (
        SEARCH_TERMS as SCRAPE_TERMS,
        get_driver,
        scrape_daraz,
        scrape_telemart,
        scrape_shophive_requests,
        scrape_goto,
        to_firestore_product as to_firestore_scraped,
    )
    SCRAPING_AVAILABLE = True
except ImportError:
    SCRAPING_AVAILABLE = False

try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False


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
    all_products = []
    search_terms = SEARCH_TERMS if API_AVAILABLE else (SCRAPE_TERMS if SCRAPING_AVAILABLE else ["phone", "laptop"])

    # 1. API products (Amazon, eBay, AliExpress)
    if API_AVAILABLE and RAPIDAPI_KEY:
        print("Khareedo - Syncing from APIs (Amazon, eBay, AliExpress)...")
        for term in search_terms:
            print(f"  Searching '{term}'...", end=" ", flush=True)
            for fetcher in [fetch_amazon, fetch_ebay, fetch_aliexpress]:
                items = fetcher(term)
                for item in items:
                    all_products.append(to_firestore_api(item))
            print("done")
    else:
        print("Skipping APIs (no RAPIDAPI_KEY or sync_real_apis not available)")

    # 2. Scraped products (Shophive via requests, Daraz/Telemart via Selenium)
    if SCRAPING_AVAILABLE:
        print("\nScraping Pakistani stores (Shophive, Daraz, Telemart)...")
        for term in search_terms:
            items = scrape_shophive_requests(term)
            for item in items:
                all_products.append(to_firestore_scraped(item))
        driver = None
        try:
            driver = get_driver()
            for term in search_terms:
                for scraper in [scrape_daraz, scrape_telemart]:
                    items = scraper(driver, term)
                    if not items and scraper.__name__ == "scrape_telemart":
                        items = scrape_goto(driver, term)
                    for item in items:
                        all_products.append(to_firestore_scraped(item))
        except Exception as e:
            print(f"  Selenium scraping error: {e}")
        finally:
            if driver:
                try:
                    driver.quit()
                except Exception:
                    pass
    else:
        print("Skipping scraping (selenium/beautifulsoup4 not installed)")

    merged = merge_by_name(all_products)
    print(f"\nTotal unique products: {len(merged)}")

    if not merged:
        print("No products. Check API key and/or install: pip install selenium webdriver-manager beautifulsoup4")
        return

    if push_to_firebase(merged):
        print("Done. All products pushed to Firestore. Refresh your Android app.")
    else:
        out_path = os.path.join(os.path.dirname(__file__), "all_products.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump({"products": merged}, f, indent=2)
        print(f"Saved to {out_path} (Firebase not configured)")


if __name__ == "__main__":
    main()
