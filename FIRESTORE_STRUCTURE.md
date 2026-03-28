# Firestore Structure for Khareedo Farokhat

Use this structure when populating Firestore from your Python/Selenium scraper.

## Collection: `products`

Each document represents one product with prices from multiple vendors.

| Field       | Type           | Description                    |
|------------|----------------|--------------------------------|
| `name`     | string         | Product name                   |
| `category` | string         | e.g. "Electronics", "Phones"   |
| `imageUrl` | string         | Optional image URL             |
| `prices`   | array of maps  | See below                      |
| `lastUpdated` | number (long) | Timestamp (ms)                 |

### `prices` array item

| Field    | Type    | Description              |
|----------|---------|--------------------------|
| `vendor` | string  | e.g. "Daraz", "Amazon PK"|
| `price`  | number  | Price in PKR             |
| `url`    | string  | Link to product on vendor site |
| `inStock`| boolean | Availability             |

### Example document

```json
{
  "name": "Samsung Galaxy A54",
  "category": "Phones",
  "imageUrl": "https://...",
  "prices": [
    {
      "vendor": "Daraz",
      "price": 89999,
      "url": "https://www.daraz.pk/...",
      "inStock": true
    },
    {
      "vendor": "Amazon PK",
      "price": 92500,
      "url": "https://www.amazon.pk/...",
      "inStock": true
    }
  ],
  "lastUpdated": 1708012800000
}
```

## Collection: `favorites` (user subcollection)

Structure: `favorites/{userId}/items/{itemId}`

- `userId` = Firebase Auth UID (anonymous or email)
- Each item in `items` subcollection:
  - `productId` (string)
  - `productName` (string)
  - `addedAt` (number, timestamp)

## Firestore Rules (for development)

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /products/{productId} {
      allow read: if true;
      allow write: if false;  // Python (Admin SDK) bypasses rules
    }
    match /favorites/{userId}/items/{itemId} {
      allow read, write: if request.auth != null && request.auth.uid == userId;
    }
  }
}
```

Note: Python script uses firebase-admin (Service Account) which bypasses these rules.
