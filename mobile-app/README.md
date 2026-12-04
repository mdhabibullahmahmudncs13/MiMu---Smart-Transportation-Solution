# MiMu Mobile App (Android APK Build & Deployment Guide)

This guide documents the procedures for compiling and testing the Python Flet mobile application as a standalone Android APK and Google Play App Bundle (`.aab`).

---

## 1. Prerequisites

1. **Python 3.10 or 3.11** installed on host.
2. **Java Development Kit (JDK 17 or 21)** installed (`java -version`).
3. **Android SDK & Command-line Tools** with environment variables set:
   ```bash
   export ANDROID_HOME=$HOME/Android/Sdk
   export PATH=$PATH:$ANDROID_HOME/tools:$ANDROID_HOME/platform-tools
   ```
4. **Python Virtual Environment & Dependencies:**
   ```bash
   cd "mobile-app"
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

---

## 2. Desktop Preview & Local Testing

Before compiling to APK, verify all screens, navigation, and API interactions on desktop:

```bash
cd "mobile-app"
source .venv/bin/activate
python main.py
```

*Note: In desktop preview, the application connects to `http://127.0.0.1:8001`.*

---

## 3. Building the Android Debug APK

To compile the application into a standalone `.apk` for installation on an Android emulator or physical device:

```bash
cd "mobile-app"
source .venv/bin/activate
flet build apk --project mimu --org com.mimu.transportation
```

Output APK will be located at:
```
mobile-app/build/apk/app-release.apk
```

---

## 4. Deploying to an Android Emulator or Physical Device

### A. Android Emulator
1. Launch Android Emulator (API 26+ recommended).
2. Install APK via ADB:
   ```bash
   adb install -r build/apk/app-release.apk
   ```
3. *Note: Android emulators access the backend running on your host machine via the special loopback address: `http://10.0.2.2:8000` (configured in `mobile-app/config.py`).*

### B. Physical Android Smartphone
1. Enable **Developer Options** and **USB Debugging** on your phone.
2. Connect phone via USB. Verify device detection:
   ```bash
   adb devices
   ```
3. Install APK:
   ```bash
   adb install -r build/apk/app-release.apk
   ```
4. *Note: When running on a physical phone, set `MIMU_API_URL` to your computer's local Wi-Fi IP (e.g. `http://192.168.1.100:8000`) or your deployed HTTPS backend.*

---

## 5. Building for Google Play (App Bundle)

When ready to publish to Google Play Console:

```bash
cd "mobile-app"
source .venv/bin/activate
flet build aab --project mimu --org com.mimu.transportation
```

Output bundle will be located at:
```
mobile-app/build/aab/app-release.aab
```
