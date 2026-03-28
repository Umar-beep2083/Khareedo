# Khareedo - Python Sync Scripts

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Get Firebase Service Account Key:
   - Firebase Console → Project Settings → Service Accounts
   - Click "Generate new private key"
   - Save as `serviceAccountKey.json` in this `python/` folder

## Sync Scripts

| Script | Data Source | Use Case |
|--------|-------------|----------|
| `sync_to_firebase.py` | Demo APIs (Fake Store, DummyJSON, etc.) | Testing without API keys |
| `sync_real_apis.py` | Amazon, eBay, AliExpress (RapidAPI) | International stores |
| `sync_scraping.py` | Daraz, Telemart, Shophive (Selenium) | Pakistani stores |
| `sync_all.py` | APIs + Scraping combined | Full sync – all stores |

## Run

```powershell
# Full sync (recommended)
python sync_all.py

# APIs only
python sync_real_apis.py

# Pakistani stores only (requires Chrome)
python sync_scraping.py

# Demo data
python sync_to_firebase.py
```

See `REAL_APIS_SETUP.md` and `SCRAPING_SETUP.md` for details.
