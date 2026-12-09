/// Backend URL. 10.0.2.2 is the host machine from the Android emulator.
/// Override at build time:
///   flutter run --dart-define=API_BASE_URL=http://192.168.1.10:8000
///   flutter build apk --release --dart-define=API_BASE_URL=https://records.example.edu
const String kBaseUrl =
    String.fromEnvironment('API_BASE_URL', defaultValue: 'http://10.0.2.2:8000');
