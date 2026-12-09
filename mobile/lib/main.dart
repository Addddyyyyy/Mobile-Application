import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'core/api_client.dart';
import 'providers/auth_provider.dart';
import 'screens/auth_screens.dart';
import 'screens/home_screen.dart';

void main() {
  final api = ApiClient();
  final auth = AuthProvider(api)..init();
  runApp(MultiProvider(
    providers: [
      Provider<ApiClient>.value(value: api),
      ChangeNotifierProvider<AuthProvider>.value(value: auth),
    ],
    child: const RecordsApp(),
  ));
}

class RecordsApp extends StatelessWidget {
  const RecordsApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Records Office',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(colorSchemeSeed: const Color(0xFF1F4E9C), useMaterial3: true),
      home: Consumer<AuthProvider>(builder: (_, auth, __) {
        if (auth.booting) return const Scaffold(body: Center(child: CircularProgressIndicator()));
        return auth.user == null ? const LoginScreen() : const HomeScreen();
      }),
    );
  }
}
