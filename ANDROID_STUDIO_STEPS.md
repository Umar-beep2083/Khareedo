# Android Studio – Get Khareedo App Working

## Step 1: Enable Firestore (Firebase Console)

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Open project **khareedoapp-bd17a**
3. Click **Firestore Database** in the left menu
4. If prompted, click **Create database** → choose **Start in test mode** → pick a region → **Enable**
5. Go to **Rules** tab and use:

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /products/{productId} {
      allow read: if true;
      allow write: if false;
    }
    match /favorites/{userId}/items/{itemId} {
      allow read, write: if request.auth != null && request.auth.uid == userId;
    }
  }
}
```

6. Click **Publish**

---

## Step 2: Sync & Build in Android Studio

1. Open **Android Studio**
2. **File → Open** → select `KhareedoApp` folder
3. Wait for Gradle sync (bottom status bar)
4. **Build → Clean Project**
5. **Build → Rebuild Project**
6. Click green **Run** button (or **Shift+F10**)
7. Choose emulator or device

---

## Step 3: If App Crashes or Shows Blank

- Open **View → Tool Windows → Logcat**
- Filter by "Error" or your package `com.khareedo.app`
- Share the error message

---

## Step 4: If No Products Show

- Confirm Python script ran: `Pushed 20 products to Firestore`
- In Firebase Console → Firestore → check that `products` has documents
- Ensure Firestore rules allow read (Step 1)
