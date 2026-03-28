# Web Scraping Setup – Daraz, Telemart, Shophive

Scrapers for **Pakistani stores** (prices in PKR).

---

## How It Works

| Store | Method | Notes |
|-------|--------|-------|
| **Shophive** | `requests` + BeautifulSoup | No Chrome needed. Server-rendered HTML. |
| **Daraz** | Selenium | JS-rendered. May block headless browsers. |
| **Telemart** | Selenium | Magento. Falls back to Goto.com.pk if empty. |

---

## Prerequisites

1. **For Shophive only:** `pip install requests beautifulsoup4`
2. **For Daraz/Telemart:** Chrome browser + `pip install selenium webdriver-manager`

Full install:
```powershell
pip install -r requirements.txt
```

---

## Run Scraping Only (Pakistani stores)

```powershell
cd python
python sync_scraping.py
```

- **Shophive** runs first (fast, no Chrome)
- **Daraz** and **Telemart** run via Selenium (requires Chrome)

---

## Current Status

- **Shophive:** Working (requests-based)
- **Daraz:** May return 0 if site blocks headless Chrome. Try running with visible browser or different network.
- **Telemart:** May need selector updates. Goto.com.pk used as fallback.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Shophive 0 products | Check internet. Shophive may have changed HTML. |
| Daraz 0 products | Daraz may block automation. Try non-headless: edit `sync_scraping.py`, change `--headless=new` to comment out. |
| Telemart error | Chrome may crash. Script falls back to Goto.com.pk. |
| ChromeDriver not found | webdriver-manager auto-downloads. Ensure Chrome is installed. |

---

## Scripts Overview

| Script | Purpose |
|--------|---------|
| `sync_real_apis.py` | APIs only (Amazon, eBay, AliExpress) |
| `sync_scraping.py` | Scraping only (Daraz, Telemart, Shophive) |
| `sync_all.py` | Both – full sync |
