import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import '../core/api_client.dart';
import '../models/models.dart';

class AuthProvider extends ChangeNotifier {
  final ApiClient api;
  final _storage = const FlutterSecureStorage();
  AppUser? user;
  bool booting = true;
  String? notice; // e.g. "Session expired"

  AuthProvider(this.api) {
    api.onUnauthorized = _sessionExpired;
  }

  Future<void> init() async {
    try {
      final saved = await _storage.read(key: 'token');
      if (saved != null) {
        api.token = saved;
        try {
          user = AppUser.fromJson(await api.get('/api/auth/me/'));
        } on ApiException catch (e) {
          api.token = null;
          if (e.status == 401) {
            await _storage.delete(key: 'token');
            notice = 'Your saved session expired. Please sign in again.';
          } else {
            notice = e.message;
          }
        }
      }
    } catch (e) {
      api.token = null;
      user = null;
      notice = 'Unable to restore your saved session: $e';
    } finally {
      booting = false;
      notifyListeners();
    }
  }

  Future<void> _store(Map<String, dynamic> res) async {
    final token = res['token'] as String;
    final authenticatedUser = AppUser.fromJson(
      res['user'] as Map<String, dynamic>,
    );
    await _storage.write(key: 'token', value: token);
    api.token = token;
    user = authenticatedUser;
    notice = null;
    notifyListeners();
  }

  Future<void> login(String username, String password) async => _store(
    await api.post('/api/auth/login/', {
      'username': username,
      'password': password,
    }) as Map<String, dynamic>,
  );

  Future<void> register(Map<String, dynamic> data) async => _store(
    await api.post('/api/auth/register/', data) as Map<String, dynamic>,
  );

  Future<void> updateProfile(Map<String, dynamic> data) async {
    user = AppUser.fromJson(
      await api.patch('/api/auth/me/', data) as Map<String, dynamic>,
    );
    notifyListeners();
  }

  Future<void> logout() async {
    Object? logoutError;
    try {
      await api.post('/api/auth/logout/');
    } catch (e) {
      logoutError = e;
    }
    await _clear();
    if (logoutError != null) {
      throw ApiException('Signed out on this device, but the server could not revoke the token: $logoutError');
    }
  }

  Future<void> _sessionExpired() async {
    api.token = null;
    user = null;
    notice = 'Your session expired. Please sign in again.';
    try {
      await _storage.delete(key: 'token');
    } catch (e) {
      notice = 'Your session expired, but the saved token could not be removed: $e';
    }
    notifyListeners();
  }

  Future<void> _clear() async {
    api.token = null;
    user = null;
    notifyListeners();
    await _storage.delete(key: 'token');
  }
}
