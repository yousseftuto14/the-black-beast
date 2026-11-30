import 'dart:convert';

import 'package:http/http.dart' as http;

import '../config/app_config.dart';

/// Client JSON minimal, sans dépendance à un backend Render ou local.
class ApiClient {
  ApiClient({required this.baseUrl, http.Client? client})
      : _client = client ?? http.Client();

  final String baseUrl;
  final http.Client _client;

  Uri uri(String path) =>
      Uri.parse(baseUrl.replaceAll(RegExp(r'/$'), '') + path);

  Future<Map<String, dynamic>> getJson(
    String path, {
    Duration timeout = AppConfig.networkTimeout,
  }) async {
    final response = await _client.get(uri(path)).timeout(timeout);
    if (response.statusCode != 200) {
      throw StateError('HTTP ${response.statusCode} sur $path');
    }
    final decoded = jsonDecode(response.body);
    if (decoded is! Map<String, dynamic>) {
      throw const FormatException('Réponse JSON attendue (objet)');
    }
    return decoded;
  }

  void dispose() => _client.close();
}
