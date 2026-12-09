# Mobile app

The Android project is included in `android/`. From this directory:

```powershell
flutter pub get
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000
```

`10.0.2.2` reaches the host computer from an Android emulator. For a physical
phone, use the computer's LAN IP and run Django on `0.0.0.0:8000`.

Debug Android builds permit HTTP for local development. Release builds do not;
use an HTTPS API URL when building a release:

```powershell
flutter build apk --release --dart-define=API_BASE_URL=https://records.example.edu
```
