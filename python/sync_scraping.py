"""
Khareedo - Sync from Pakistani stores via Web Scraping
Daraz, Telemart, Shophive (prices already in PKR)

Shophive: requests + BeautifulSoup (server-rendered)
Daraz, Telemart: Selenium (JS-rendered)

Requires: pip install requests beautifulsoup4
For Daraz/Telemart: pip install selenium webdriver-manager + Chrome browser
"""
import json
import os
import re
import time

import requests
from bs4 import BeautifulSoup

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

try:
    import undetected_chromedriver as uc
    UC_AVAILABLE = True
except ImportError:
    UC_AVAILABLE = False

try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False

# Search terms for Pakistani stores
SEARCH_TERMS = ["phone", "laptop", "headphones", "mobile", "watch"]

# Max products per store per search
MAX_PER_STORE = 10

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
}


def get_driver(use_undetected: bool = False):
    """Create Chrome driver. use_undetected=True helps bypass Daraz bot detection."""
    if use_undetected and UC_AVAILABLE:
        opts = uc.ChromeOptions()
        if os.environ.get("HEADLESS", "1") != "0":
            opts.add_argument("--headless=new")
        return uc.Chrome(options=opts)
    opts = Options()
    if os.environ.get("HEADLESS", "1") != "0":
        opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1920,1080")
    opts.add_argument("--user-agent=" + HEADERS["User-Agent"])
    opts.add_argument("--disable-blink-features=AutomationControlled")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=opts)


def parse_price_pkr(text: str) -> float:
    """Extract numeric price from 'Rs 1,234' or 'Rs. 1234' etc."""
    if not text:
        return 0.0
    match = re.search(r"Rs\.?\s*([\d,]+(?:\.\d+)?)", text, re.IGNORECASE)
    if match:
        return float(match.group(1).replace(",", ""))
    match = re.search(r"([\d,]+(?:\.\d+)?)", text)
    if match:
        return float(match.group(1).replace(",", ""))
    return 0.0


def scrape_shophive_requests(query: str) -> list:
    """Scrape Shophive via requests (server-rendered HTML - no Selenium needed)."""
    products = []
    url = f"https://www.shophive.com/catalogsearch/result/?q={query.replace(' ', '+')}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        items = soup.select("li.item.product")
        if not items:
            items = soup.select(".product-item")
        if not items:
            items = soup.select("[class*='product-item']")

        for item in items[:MAX_PER_STORE]:
            try:
                link = item.select_one("a.product-item-link, a[href*='shophive.com']")
                if not link:
                    link = item.find("a", href=re.compile(r"shophive\.com/[a-z0-9-]+"))
                if not link:
                    continue
                href = link.get("href", "")
                if not href.startswith("http"):
                    href = "https://www.shophive.com" + href
                if "/catalogsearch/" in href or "/customer/" in href:
                    continue
                title = link.get_text(strip=True)[:200]
                if not title or len(title) < 3:
                    continue

                price_el = item.select_one(".price, .special-price, .minimal-price")
                if price_el:
                    price_text = price_el.get_text(strip=True)
                else:
                    price_text = item.get_text()
                price = parse_price_pkr(price_text)
                if price <= 0:
                    continue

                img = item.select_one("img")
                img_url = img.get("src", "") if img else ""

                products.append({
                    "name": title,
                    "category": "Electronics",
                    "imageUrl": img_url,
                    "price_pkr": price,
                    "url": href,
                    "store": "Shophive",
                })
            except Exception:
                continue
    except Exception as e:
        print(f"    Shophive (requests) error: {e}")
    return products


def scrape_daraz(driver, query: str) -> list:
    """Scrape Daraz.pk search results (JS-rendered, needs Selenium)."""
    products = []
    url = f"https://www.daraz.pk/catalog/?q={query.replace(' ', '+')}"
    try:
        driver.get(url)
        time.sleep(6)
        # Wait for product links or price elements
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "a[href*='daraz.pk'], [class*='price'], [class*='Price']"))
            )
        except Exception:
            pass
        time.sleep(4)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
        time.sleep(2)
        soup = BeautifulSoup(driver.page_source, "html.parser")

        # Daraz: product links match /products/... or -i123-s456.html
        seen_urls = set()
        for link in soup.find_all("a", href=re.compile(r"daraz\.pk.*(/products/|-i\d+-s\d+\.html)")):
            try:
                href = link.get("href", "")
                if not href or href in seen_urls:
                    continue
                if not href.startswith("http"):
                    href = "https://www.daraz.pk" + href
                seen_urls.add(href)

                title = link.get_text(strip=True)[:200]
                if not title or len(title) < 5:
                    continue

                parent = link.parent
                for _ in range(5):
                    if not parent:
                        break
                    price_el = parent.select_one("[class*='price'], [class*='Price']")
                    if price_el:
                        price_text = price_el.get_text(strip=True)
                        price = parse_price_pkr(price_text)
                        if price > 0:
                            img = parent.select_one("img") or link.select_one("img")
                            img_url = img.get("src", "") if img else ""
                            products.append({
                                "name": title,
                                "category": "Electronics",
                                "imageUrl": img_url,
                                "price_pkr": price,
                                "url": href,
                                "store": "Daraz",
                            })
                            break
                    parent = getattr(parent, "parent", None)

                if len(products) >= MAX_PER_STORE:
                    break
            except Exception:
                continue
    except Exception as e:
        print(f"    Daraz error: {e}")
    return products


def scrape_telemart(driver, query: str) -> list:
    """Scrape Telemart.pk search results (Magento-style, JS-rendered)."""
    products = []
    for base_url in ["https://www.telemart.pk", "https://telemart.pk"]:
        url = f"{base_url}/catalogsearch/result/?q={query.replace(' ', '+')}"
        try:
            driver.get(url)
            time.sleep(5)
            WebDriverWait(driver, 12).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(3)
            soup = BeautifulSoup(driver.page_source, "html.parser")

            for item in soup.select("li.item.product")[:MAX_PER_STORE]:
                try:
                    link = item.select_one("a.product-item-link")
                    if not link:
                        continue
                    href = link.get("href", "")
                    if not href.startswith("http"):
                        href = base_url + href
                    title = link.get_text(strip=True)[:200]
                    if not title or len(title) < 3:
                        continue

                    price_el = item.select_one(".price, .special-price")
                    price_text = price_el.get_text(strip=True) if price_el else ""
                    price = parse_price_pkr(price_text)
                    if price <= 0:
                        continue

                    img = item.select_one("img")
                    img_url = img.get("src", "") if img else ""
                    products.append({
                        "name": title,
                        "category": "Electronics",
                        "imageUrl": img_url,
                        "price_pkr": price,
                        "url": href,
                        "store": "Telemart",
                    })
                except Exception:
                    continue
            if products:
                break
        except Exception as e:
            continue
    return products


def scrape_goto(driver, query: str) -> list:
    """Scrape Goto.com.pk (fallback when Telemart fails)."""
    products = []
    url = f"https://www.goto.com.pk/catalogsearch/result/?q={query.replace(' ', '+')}"
    try:
        driver.get(url)
        time.sleep(4)
        soup = BeautifulSoup(driver.page_source, "html.parser")
        for item in soup.select("li.item.product")[:MAX_PER_STORE]:
            try:
                link = item.select_one("a.product-item-link")
                if not link:
                    continue
                href = link.get("href", "")
                if not href.startswith("http"):
                    href = "https://www.goto.com.pk" + href
                title = link.get_text(strip=True)[:200]
                if not title or len(title) < 3:
                    continue
                price_el = item.select_one(".price, .special-price")
                price = parse_price_pkr(price_el.get_text(strip=True) if price_el else "")
                if price <= 0:
                    continue
                img = item.select_one("img")
                products.append({
                    "name": title,
                    "category": "Electronics",
                    "imageUrl": img.get("src", "") if img else "",
                    "price_pkr": price,
                    "url": href,
                    "store": "Goto",
                })
            except Exception:
                continue
    except Exception as e:
        print(f"    Goto error: {e}")
    return products


def scrape_shophive(driver, query: str) -> list:
    """Scrape Shophive.com search results (Magento-style)."""
    products = []
    url = f"https://www.shophive.com/catalogsearch/result/?q={query.replace(' ', '+')}"
    try:
        driver.get(url)
        time.sleep(3)
        WebDriverWait(driver, 12).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(2)
        soup = BeautifulSoup(driver.page_source, "html.parser")

        cards = (
            soup.select(".product-item")
            or soup.select(".product-item-info")
            or soup.select(".item.product")
            or soup.select("[class*='product-item']")
            or soup.select("li.item.product")
        )
        if not cards:
            cards = soup.find_all("a", href=re.compile(r"shophive\.com/[a-z0-9-]+/?$"))[:25]
        if not cards:
            cards = soup.find_all("div", class_=re.compile(r"product", re.I))[:20]

        for card in cards[:MAX_PER_STORE]:
            try:
                link = card if card.name == "a" else (card.select_one("a.product-item-link, a[href*='shophive']") or card.find("a", href=True))
                if not link:
                    continue
                href = link.get("href", "")
                if not href.startswith("http"):
                    href = "https://www.shophive.com" + href

                title = (link.get_text(strip=True) if link else "")[:200]
                if not title or len(title) < 3:
                    continue

                price_container = card.parent if card.name == "a" else card
                price_el = price_container.select_one(".price, .special-price, .regular-price") if price_container else card.select_one(".price, .special-price, .regular-price")
                price_text = price_el.get_text(strip=True) if price_el else ""
                price = parse_price_pkr(price_text)
                if price <= 0:
                    continue

                img = card.select_one("img")
                img_url = img.get("src", "") if img else ""

                products.append({
                    "name": title,
                    "category": "Electronics",
                    "imageUrl": img_url,
                    "price_pkr": price,
                    "url": href,
                    "store": "Shophive",
                })
            except Exception:
                continue
    except Exception as e:
        print(f"    Shophive error: {e}")
    return products


def to_firestore_product(p: dict) -> dict:
    """Convert scraped product to Firestore format (price already in PKR)."""
    return {
        "name": p["name"],
        "category": p.get("category", "Electronics"),
        "imageUrl": p.get("imageUrl", ""),
        "prices": [
            {"vendor": p["store"], "price": round(p["price_pkr"]), "url": p.get("url", ""), "inStock": True},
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


def push_to_firebase(products: list, merge_with_existing: bool = False) -> bool:
    """Push to Firestore. If merge_with_existing, append to products instead of replace."""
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
        print("Missing serviceAccountKey.json (or khareedoapp-*-firebase-adminsdk-*.json)")
        return False
    cred = credentials.Certificate(key_path)
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)
    db = firestore.client()
    col = db.collection("products")

    if not merge_with_existing:
        for doc in col.stream():
            doc.reference.delete()

    for p in products:
        col.add(p)
    return True


def main():
    print("Khareedo - Scraping Pakistani stores (Daraz, Telemart, Shophive)...")
    all_products = []

    # 1. Shophive via requests (no Selenium - fast, reliable)
    print("\n--- Shophive (requests) ---")
    for term in SEARCH_TERMS:
        print(f"  Searching '{term}'...", end=" ", flush=True)
        items = scrape_shophive_requests(term)
        for item in items:
            all_products.append(to_firestore_product(item))
        print(f"{len(items)} products")

    # 2. Daraz + Telemart via Selenium (JS-rendered)
    if SELENIUM_AVAILABLE:
        print("\n--- Daraz, Telemart (Selenium) ---")
        driver = None
        try:
            driver = get_driver(use_undetected=UC_AVAILABLE)
            for term in SEARCH_TERMS:
                print(f"  Searching '{term}'...")
                for store_name, scraper in [
                    ("Daraz", scrape_daraz),
                    ("Telemart", scrape_telemart),
                ]:
                    print(f"    {store_name}...", end=" ", flush=True)
                    items = scraper(driver, term)
                    if not items and store_name == "Telemart":
                        items = scrape_goto(driver, term)
                        if items:
                            store_name = "Goto"
                    for item in items:
                        all_products.append(to_firestore_product(item))
                    print(f"{len(items)} products")
        except Exception as e:
            print(f"  Selenium error: {e}")
        finally:
            if driver:
                try:
                    driver.quit()
                except Exception:
                    pass
    else:
        print("\n(Skip Daraz/Telemart: install selenium, webdriver-manager + Chrome)")

    merged = merge_by_name(all_products)
    print(f"\nTotal unique products from Pakistani stores: {len(merged)}")

    if not merged:
        print("No products scraped. Sites may have changed structure or blocked the request.")
        return

    if push_to_firebase(merged, merge_with_existing=False):
        print("Done. Pakistani store products pushed to Firestore.")
    else:
        out_path = os.path.join(os.path.dirname(__file__), "scraped_products.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump({"products": merged}, f, indent=2)
        print(f"Saved to {out_path} (Firebase not configured)")


if __name__ == "__main__":
    main()
