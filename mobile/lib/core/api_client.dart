import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:http/http.dart' as http;

import 'config.dart';

class ApiException implements Exception {
  final String message;
  final int? status;
  ApiException(this.message, {this.status});
  @override
  String toString() => message;
}

String _flatten(dynamic d) {
  if (d is Map) return d.values.map(_flatten).where((s) => s.isNotEmpty).join('\n');
  if (d is List) return d.map(_flatten).join('\n');
  return d?.toString() ?? '';
}

class ApiClient {
  String? token;
  void Function()? onUnauthorized;

  Map<String, String> get headers => {
        'Accept': 'application/json',
        if (token != null) 'Authorization': 'Token $token',
      };

  Uri _uri(String path, [Map<String, String>? q]) =>
      Uri.parse('$kBaseUrl$path').replace(queryParameters: q);

  Future<dynamic> _run(Future<http.Response> Function() call) async {
    try {
      final res = await call().timeout(const Duration(seconds: 25));
      return _handle(res);
    } on SocketException {
      throw ApiException('No internet connection. Check your network and try again.');
    } on TimeoutException {
      throw ApiException('The server took too long to respond. Please try again.');
    } on http.ClientException {
      throw ApiException('Could not reach the server. Please try again.');
    }
  }

  dynamic _handle(http.Response res) {
    dynamic body;
    if (res.body.isNotEmpty) {
      try {
        body = jsonDecode(utf8.decode(res.bodyBytes));
      } catch (_) {
        body = null;
      }
    }
    if (res.statusCode >= 200 && res.statusCode < 300) return body;
    final err = (body is Map) ? body['error'] : null;
    var message = 'Request failed (${res.statusCode}).';
    if (err is Map) {
      final details = _flatten(err['details']);
      message = details.isNotEmpty ? details : (err['message']?.toString() ?? message);
    }
    if (res.statusCode == 401 && token != null) onUnauthorized?.call();
    throw ApiException(message, status: res.statusCode);
  }

  Future<dynamic> get(String path, [Map<String, String>? q]) =>
      _run(() => http.get(_uri(path, q), headers: headers));

  Future<dynamic> post(String path, [Map<String, dynamic>? body]) => _run(() => http.post(
        _uri(path),
        headers: {...headers, 'Content-Type': 'application/json'},
        body: jsonEncode(body ?? {}),
      ));

  Future<dynamic> patch(String path, Map<String, dynamic> body) => _run(() => http.patch(
        _uri(path),
        headers: {...headers, 'Content-Type': 'application/json'},
        body: jsonEncode(body),
      ));

  /// Multipart upload; [filePaths] are sent under the repeated field "attachments".
  Future<dynamic> multipart(String path, Map<String, String> fields, List<String> filePaths) =>
      _run(() async {
        final req = http.MultipartRequest('POST', _uri(path))
          ..headers.addAll(headers)
          ..fields.addAll(fields);
        for (final p in filePaths) {
          req.files.add(await http.MultipartFile.fromPath('attachments', p));
        }
        return http.Response.fromStream(await req.send());
      });
}
