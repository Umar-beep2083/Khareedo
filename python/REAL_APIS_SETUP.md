# Real APIs Setup Guide – Amazon, eBay, AliExpress

Use **one RapidAPI account** for all 3 stores. Same API key works for all.

---

## Step 1: Create RapidAPI Account (5 min)

1. Go to **https://rapidapi.com**
2. Click **Sign Up** (free)
3. Verify your email

---

## Step 2: Subscribe to 3 APIs (Free Plans)

### 1. Amazon – Real-Time Amazon Data
- **Link:** https://rapidapi.com/letscrape-6bRBa3QguO5/api/real-time-amazon-data
- Click **Pricing** → **BASIC** → **Subscribe** (100 free requests/month)
- Endpoint: `GET /search` (product search)

### 2. eBay – eBay Average Selling Price
- **Link:** https://rapidapi.com/ecommet/api/ebay-average-selling-price
- Click **Pricing** → **Basic** → **Subscribe**
- Endpoint: `POST /findCompletedItems` (sold/completed listings)

### 3. AliExpress – Product Search + Coupons
- **Ali Express API** (product search): https://rapidapi.com/rene.meuselwitz/api/ali-express1  
  - Endpoint: `GET /products/search`
- **AliExpress Business API** (coupons): Search "aliexpress-business-api" on RapidAPI  
  - Host: `aliexpress-business-api.p.rapidapi.com`  
  - Endpoint: `GET /getcoupons.php`
- Subscribe to both for best results. Product search is primary; coupons used as fallback.

---

## Step 3: Get Your API Key

1. After subscribing, go to **https://rapidapi.com/developer/apps**
2. Click your app (or create one)
3. Copy the **X-RapidAPI-Key** value

---

## Step 4: Add Key to Python Script

1. Open `sync_real_apis.py` (in the python folder)
2. Find the line: `RAPIDAPI_KEY = os.environ.get("RAPIDAPI_KEY", "")`
3. Change to: `RAPIDAPI_KEY = "your-actual-key-here"` (paste your key)

---

## Step 5: Run the Sync

```powershell
cd C:\Users\umari\OneDrive\Desktop\Anwaiz\Khareedo\KhareedoApp\python
& "C:\Users\umari\AppData\Local\Programs\Python\Python312\python.exe" sync_real_apis.py
```

---

## Limits (Free Tier)

| API        | Free Requests |
|-----------|----------------|
| Amazon    | 100/month      |
| eBay      | Varies         |
| AliExpress| Varies         |

Use sparingly for FYP demo. Each sync uses ~3–10 requests per store.
