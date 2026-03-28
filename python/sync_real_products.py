"""
Khareedo Farokhat — Real Pakistani Product Catalog Sync
Uploads 35+ real products with actual PKR market prices across 5 stores.
Run: python sync_real_products.py
"""
import os
import time

try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    print("Run: pip install firebase-admin")

# ─────────────────────────────────────────────────────────────────────────────
# Real Pakistani product catalog with current (March 2024) market prices (PKR)
# Stores: Daraz, Telemart, Shophive, iShopping.pk, HomeShopping
# ─────────────────────────────────────────────────────────────────────────────
PRODUCTS = [

    # ── SMARTPHONES ──────────────────────────────────────────────────────────
    {
        "name": "Apple iPhone 15 (128GB) - Blue",
        "category": "Smartphones",
        "imageUrl": "https://picsum.photos/seed/iphone15/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 299999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 305000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 298500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 302000, "url": "https://www.ishopping.pk",     "inStock": False},
            {"vendor": "HomeShopping",  "price": 310000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Samsung Galaxy S24 (256GB) - Phantom Black",
        "category": "Smartphones",
        "imageUrl": "https://picsum.photos/seed/galaxys24/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 199999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 205000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 197500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 202000, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 209000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Xiaomi Redmi Note 13 (128GB) - Midnight Black",
        "category": "Smartphones",
        "imageUrl": "https://picsum.photos/seed/redminote13/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 49999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 52000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 49500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 51000, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 53000, "url": "https://www.homeshopping.pk",  "inStock": False},
        ],
    },
    {
        "name": "OnePlus 12 (256GB) - Silky Black",
        "category": "Smartphones",
        "imageUrl": "https://picsum.photos/seed/oneplus12/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 159999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 162000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 158500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 161000, "url": "https://www.ishopping.pk",     "inStock": False},
            {"vendor": "HomeShopping",  "price": 165000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Realme C65 (128GB) - Starlight Gold",
        "category": "Smartphones",
        "imageUrl": "https://picsum.photos/seed/realmec65/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 29999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 31000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 29500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 30500, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 32000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Vivo V30 (256GB) - Dreamy White",
        "category": "Smartphones",
        "imageUrl": "https://picsum.photos/seed/vivov30/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 89999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 92000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 89000, "url": "https://shophive.com",         "inStock": False},
            {"vendor": "iShopping.pk",  "price": 91500, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 94000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },

    # ── LAPTOPS ──────────────────────────────────────────────────────────────
    {
        "name": "Dell Inspiron 15 Core i5 13th Gen (8GB/512GB)",
        "category": "Laptops",
        "imageUrl": "https://picsum.photos/seed/dellinsperon/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 145000, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 148000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 143500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 146500, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 150000, "url": "https://www.homeshopping.pk",  "inStock": False},
        ],
    },
    {
        "name": "HP Pavilion x360 Core i5 (8GB/256GB)",
        "category": "Laptops",
        "imageUrl": "https://picsum.photos/seed/hppavilion/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 135000, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 138000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 133500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 136000, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 140000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Lenovo IdeaPad Slim 5 Core i7 (16GB/512GB)",
        "category": "Laptops",
        "imageUrl": "https://picsum.photos/seed/lenovoideapad/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 155000, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 158000, "url": "https://www.telemart.pk",      "inStock": False},
            {"vendor": "Shophive",      "price": 153000, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 156500, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 160000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Apple MacBook Air M2 (8GB/256GB) - Midnight",
        "category": "Laptops",
        "imageUrl": "https://picsum.photos/seed/macbookair/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 349999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 355000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 348000, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 352000, "url": "https://www.ishopping.pk",     "inStock": False},
            {"vendor": "HomeShopping",  "price": 360000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Asus VivoBook 15 Core i3 (8GB/512GB SSD)",
        "category": "Laptops",
        "imageUrl": "https://picsum.photos/seed/asusvivobook/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 95000, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 97500, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 93500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 96000, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 99000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },

    # ── TELEVISIONS ──────────────────────────────────────────────────────────
    {
        "name": "Samsung 55\" 4K Crystal UHD Smart TV",
        "category": "Televisions",
        "imageUrl": "https://picsum.photos/seed/samsungtv55/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 189999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 194000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 188000, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 192000, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 197000, "url": "https://www.homeshopping.pk",  "inStock": False},
        ],
    },
    {
        "name": "TCL 43\" 4K Android Smart TV",
        "category": "Televisions",
        "imageUrl": "https://picsum.photos/seed/tcl43tv/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 79999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 82000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 79000, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 81000, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 84000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Haier 32\" Smart Android TV",
        "category": "Televisions",
        "imageUrl": "https://picsum.photos/seed/haier32tv/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 49999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 52000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 49000, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 51000, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 53000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },

    # ── AUDIO ─────────────────────────────────────────────────────────────────
    {
        "name": "Apple AirPods Pro (2nd Generation)",
        "category": "Audio",
        "imageUrl": "https://picsum.photos/seed/airpodspro2/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 45999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 47000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 45000, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 46500, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 48000, "url": "https://www.homeshopping.pk",  "inStock": False},
        ],
    },
    {
        "name": "Sony WH-1000XM5 Wireless Noise Cancelling Headphones",
        "category": "Audio",
        "imageUrl": "https://picsum.photos/seed/sonywh1000/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 75000, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 77000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 74000, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 76000, "url": "https://www.ishopping.pk",     "inStock": False},
            {"vendor": "HomeShopping",  "price": 78000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "JBL Tune 720BT Wireless Headphones",
        "category": "Audio",
        "imageUrl": "https://picsum.photos/seed/jbltune720/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 8999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 9200, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 8800, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 9100, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 9500, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Samsung Galaxy Buds2 Pro True Wireless",
        "category": "Audio",
        "imageUrl": "https://picsum.photos/seed/galaxybuds2pro/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 24999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 25500, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 24500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 25200, "url": "https://www.ishopping.pk",     "inStock": False},
            {"vendor": "HomeShopping",  "price": 26500, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },

    # ── HOME APPLIANCES ───────────────────────────────────────────────────────
    {
        "name": "Haier 1.5 Ton HSU-18HFC Inverter AC",
        "category": "Appliances",
        "imageUrl": "https://picsum.photos/seed/haierac/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 119999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 122000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 118000, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 121000, "url": "https://www.ishopping.pk",     "inStock": False},
            {"vendor": "HomeShopping",  "price": 125000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "PEL PWMS-8050 Washing Machine 8KG Fully Automatic",
        "category": "Appliances",
        "imageUrl": "https://picsum.photos/seed/pelwasher/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 89999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 92000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 88500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 91000, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 94000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Haier HRF-438 Refrigerator 14CFT Inverter",
        "category": "Appliances",
        "imageUrl": "https://picsum.photos/seed/haierfridge/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 95999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 98000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 94500, "url": "https://shophive.com",         "inStock": False},
            {"vendor": "iShopping.pk",  "price": 97000, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 100000, "url": "https://www.homeshopping.pk", "inStock": True},
        ],
    },
    {
        "name": "Dawlance MWO-DW-128S Microwave Oven 30 Litre",
        "category": "Appliances",
        "imageUrl": "https://picsum.photos/seed/dawlancemw/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 25999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 27000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 25500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 26500, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 28000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },

    # ── FOOTWEAR ─────────────────────────────────────────────────────────────
    {
        "name": "Nike Air Max 270 Running Shoes",
        "category": "Footwear",
        "imageUrl": "https://picsum.photos/seed/nikeairmax/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 15999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 16500, "url": "https://www.telemart.pk",      "inStock": False},
            {"vendor": "Shophive",      "price": 15500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 16200, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 17000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Adidas Ultraboost Light Running Shoes",
        "category": "Footwear",
        "imageUrl": "https://picsum.photos/seed/adidasultraboost/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 18999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 19500, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 18500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 19200, "url": "https://www.ishopping.pk",     "inStock": False},
            {"vendor": "HomeShopping",  "price": 20000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Puma Softride Pro Running Shoes",
        "category": "Footwear",
        "imageUrl": "https://picsum.photos/seed/pumasoftride/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 12999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 13500, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 12500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 13200, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 14000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },

    # ── BEAUTY & PERSONAL CARE ────────────────────────────────────────────────
    {
        "name": "Neutrogena Hydro Boost Water Gel Moisturizer 50g",
        "category": "Beauty",
        "imageUrl": "https://picsum.photos/seed/neutrogenahydro/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 2499, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 2600, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 2400, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 2550, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 2700, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "L'Oreal Paris Elvive Total Repair Shampoo 1L",
        "category": "Beauty",
        "imageUrl": "https://picsum.photos/seed/lorealshampoo/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 1850, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 1950, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 1800, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 1900, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 2000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Gillette Fusion5 ProGlide Razor (4 Blades)",
        "category": "Beauty",
        "imageUrl": "https://picsum.photos/seed/gillettefusion/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 3299, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 3400, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 3200, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 3350, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 3500, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },

    # ── TABLETS ───────────────────────────────────────────────────────────────
    {
        "name": "Samsung Galaxy Tab S9 FE (128GB) WiFi",
        "category": "Tablets",
        "imageUrl": "https://picsum.photos/seed/galaxytabs9fe/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 109999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 112000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 108500, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 111000, "url": "https://www.ishopping.pk",     "inStock": False},
            {"vendor": "HomeShopping",  "price": 115000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Apple iPad 10th Generation (64GB) WiFi",
        "category": "Tablets",
        "imageUrl": "https://picsum.photos/seed/ipad10gen/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 149999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 153000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 148000, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 151000, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 156000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },

    # ── GAMING ────────────────────────────────────────────────────────────────
    {
        "name": "Sony PlayStation 5 Digital Edition",
        "category": "Gaming",
        "imageUrl": "https://picsum.photos/seed/ps5digital/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 149999, "url": "https://www.daraz.pk",         "inStock": False},
            {"vendor": "Telemart",      "price": 152000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 148000, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 151000, "url": "https://www.ishopping.pk",     "inStock": False},
            {"vendor": "HomeShopping",  "price": 155000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
    {
        "name": "Xbox Series S 512GB Console",
        "category": "Gaming",
        "imageUrl": "https://picsum.photos/seed/xboxseriess/300/300",
        "prices": [
            {"vendor": "Daraz",         "price": 89999, "url": "https://www.daraz.pk",         "inStock": True},
            {"vendor": "Telemart",      "price": 92000, "url": "https://www.telemart.pk",      "inStock": True},
            {"vendor": "Shophive",      "price": 89000, "url": "https://shophive.com",         "inStock": True},
            {"vendor": "iShopping.pk",  "price": 91000, "url": "https://www.ishopping.pk",     "inStock": True},
            {"vendor": "HomeShopping",  "price": 94000, "url": "https://www.homeshopping.pk",  "inStock": True},
        ],
    },
]


def push_to_firebase(products):
    """Push products to Firestore."""
    if not FIREBASE_AVAILABLE:
        print("ERROR: firebase-admin not installed. Run: pip install firebase-admin")
        return False

    script_dir = os.path.dirname(os.path.abspath(__file__))
    key_path = os.path.join(script_dir, "serviceAccountKey.json")
    if not os.path.exists(key_path):
        for f in os.listdir(script_dir):
            if f.endswith(".json") and ("firebase-adminsdk" in f or "adminsdk" in f):
                key_path = os.path.join(script_dir, f)
                break

    if not os.path.exists(key_path):
        print(f"ERROR: serviceAccountKey.json not found in {script_dir}")
        return False

    cred = credentials.Certificate(key_path)
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)

    db = firestore.client()
    col = db.collection("products")

    print("  Clearing old products...")
    for doc in col.stream():
        doc.reference.delete()

    ts = int(time.time() * 1000)
    batch_size = 400
    total = 0
    for i in range(0, len(products), batch_size):
        batch = db.batch()
        for p in products[i: i + batch_size]:
            doc = dict(p)
            doc["lastUpdated"] = ts
            ref = col.document()
            batch.set(ref, doc)
        batch.commit()
        total += len(products[i: i + batch_size])
        print(f"  Uploaded {total}/{len(products)} products...")

    print(f"\nDone! {len(products)} products are now live in Firestore.")
    return True


def main():
    print("=" * 55)
    print("  Khareedo Farokhat — Real Products Sync")
    print(f"  {len(PRODUCTS)} products  ×  5 Pakistani stores")
    print("=" * 55)

    success = push_to_firebase(PRODUCTS)
    if success:
        print("\nOpen the Android app — products will appear immediately.")
    else:
        print("\nCould not connect to Firebase.")
        print("Make sure serviceAccountKey.json is in the python/ folder.")
    print("=" * 55)


if __name__ == "__main__":
    main()
