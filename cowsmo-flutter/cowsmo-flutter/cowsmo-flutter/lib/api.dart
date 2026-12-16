import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';

const apiBaseUrl = String.fromEnvironment(
  'COWSMO_API_URL',
  defaultValue: 'http://10.0.2.2:8000/api/v1',
);

class ApiException implements Exception {
  const ApiException(this.message, this.statusCode);
  final String message;
  final int statusCode;
  @override
  String toString() => message;
}

class CowsmoApi {
  CowsmoApi({
    http.Client? client,
    FlutterSecureStorage? storage,
    String? baseUrl,
    Future<Directory> Function()? wikiCacheDirectory,
    Future<Directory> Function()? activityCacheDirectory,
  }) : _client = client ?? http.Client(),
       _storage = storage ?? const FlutterSecureStorage(),
       _wikiCacheDirectory =
           wikiCacheDirectory ?? getApplicationSupportDirectory,
       _activityCacheDirectory =
           activityCacheDirectory ?? getApplicationSupportDirectory,
       _baseUrl = (baseUrl ?? apiBaseUrl).replaceAll(RegExp(r'/+$'), '') {
    final uri = Uri.parse(_baseUrl);
    if (!uri.hasAuthority || !['http', 'https'].contains(uri.scheme)) {
      throw ArgumentError('COWSMO_API_URL debe ser una URL HTTP(S) absoluta.');
    }
    if (kReleaseMode && uri.scheme != 'https') {
      throw ArgumentError('La aplicación de producción requiere HTTPS.');
    }
  }

  final http.Client _client;
  final FlutterSecureStorage _storage;
  final Future<Directory> Function() _wikiCacheDirectory;
  final Future<Directory> Function() _activityCacheDirectory;
  final String _baseUrl;
  Future<Map<String, dynamic>>? _wikiInFlight;
  Future<void>? _refreshing;
  final _events = StreamController<Map<String, dynamic>>.broadcast();
  Stream<Map<String, dynamic>> get events => _events.stream;
  WebSocket? _socket;
  Timer? _reconnect;
  Timer? _ping;
  int _generation = 0;
  bool _closed = false;
  Future<void> _offlineFileWrites = Future<void>.value();

  void startRealtime({required bool authenticated}) {
    final generation = ++_generation;
    _reconnect?.cancel();
    _ping?.cancel();
    _socket?.close();
    _socket = null;
    unawaited(_connectRealtime(generation, authenticated));
  }

  Future<void> _connectRealtime(int generation, bool authenticated) async {
    var sessionExpired = false;
    try {
      if (authenticated) await me();
      if (_closed || generation != _generation) return;
      final token = authenticated ? await _storage.read(key: 'access') : null;
      if (authenticated && token == null) {
        throw const ApiException('La sesión ha terminado.', 401);
      }
      final base = Uri.parse(_baseUrl);
      final prefix = base.path.replaceFirst(RegExp(r'/api/v1/?$'), '');
      final uri = base.replace(
        scheme: base.scheme == 'https' ? 'wss' : 'ws',
        path: '$prefix${authenticated ? '/ws' : '/ws/public'}',
      );
      final socket = await WebSocket.connect(uri.toString())
          .timeout(const Duration(seconds: 15));
      if (_closed || generation != _generation) {
        await socket.close();
        return;
      }
      _socket = socket;
      var realtimeAuthenticated = !authenticated;
      void startPing() {
        _events.add({'type': 'reconnected'});
        _ping = Timer.periodic(const Duration(seconds: 25), (_) {
          if (socket.readyState == WebSocket.open) {
            socket.add(jsonEncode({'type': 'ping'}));
          }
        });
      }

      if (authenticated) {
        socket.add(jsonEncode({'type': 'authenticate', 'token': token}));
      } else {
        startPing();
      }
      await for (final message in socket) {
        if (message is! String) continue;
        try {
          final event = jsonDecode(message);
          if (event is! Map<String, dynamic>) continue;
          if (authenticated && !realtimeAuthenticated) {
            if (event['type'] == 'authenticated') {
              realtimeAuthenticated = true;
              startPing();
            } else if (event['type'] == 'auth.error') {
              // Revalidating the HTTP session refreshes an expired access token;
              // a transient server-side rejection will reconnect after the delay.
              await me();
              return;
            }
            continue;
          }
          if (authenticated && event['type'] == 'auth.error') {
            await me();
            return;
          }
          _events.add(event);
        } on FormatException catch (error) {
          debugPrint('Mensaje de tiempo real inválido: $error');
        }
      }
    } catch (error) {
      if (!_closed && generation == _generation) {
        debugPrint(
          'Conexión en tiempo real interrumpida (${error.runtimeType}).',
        );
        if (error is ApiException && error.statusCode == 401) {
          sessionExpired = true;
          _events.add({'type': 'session.expired'});
          return;
        }
      }
    } finally {
      if (!_closed && generation == _generation) {
        _ping?.cancel();
        _socket = null;
        _events.add({'type': 'disconnected'});
        if (!sessionExpired) {
          _reconnect = Timer(
            const Duration(seconds: 3),
            () => _connectRealtime(generation, authenticated),
          );
        }
      }
    }
  }

  Future<Map<String, dynamic>> _request(
    String method,
    String path, {
    Map<String, dynamic>? body,
    bool authenticated = false,
    bool retry = true,
    bool listResponse = false,
    String? expectedAccessToken,
  }) async {
    final token = authenticated ? await _storage.read(key: 'access') : null;
    if (expectedAccessToken != null && token != expectedAccessToken) {
      throw const ApiException('La cuenta cambió antes de sincronizar.', 0);
    }
    final request = http.Request(method, Uri.parse('$_baseUrl$path'));
    request.headers['Content-Type'] = 'application/json';
    if (token != null) request.headers['Authorization'] = 'Bearer $token';
    if (body != null) request.body = jsonEncode(body);
    final response = await http.Response.fromStream(
      await _client.send(request).timeout(const Duration(seconds: 15)),
    );
    if (response.statusCode == 401 && authenticated && retry) {
      await (_refreshing ??= _refresh().whenComplete(() => _refreshing = null));
      return _request(
        method,
        path,
        body: body,
        authenticated: true,
        retry: false,
        listResponse: listResponse,
        expectedAccessToken: expectedAccessToken,
      );
    }
    final decoded = jsonDecode(response.body);
    if (response.statusCode < 200 || response.statusCode >= 300) {
      final detail = decoded is Map ? decoded['detail'] : null;
      throw ApiException(
        detail is String
            ? detail
            : 'Error del servidor (${response.statusCode}).',
        response.statusCode,
      );
    }
    if (listResponse && decoded is List) {
      return {'items': decoded};
    }
    if (decoded is! Map<String, dynamic>) {
      throw const FormatException('Respuesta inesperada del servidor.');
    }
    return decoded;
  }

  Future<void> _saveTokens(Map<String, dynamic> data) async {
    final access = data['access_token'];
    final refresh = data['refresh_token'];
    if (access is! String || refresh is! String) {
      throw const FormatException(
        'La respuesta no contiene credenciales válidas.',
      );
    }

    await _storage.write(key: 'access', value: access);
    await _storage.write(key: 'refresh', value: refresh);
  }

  Future<void> _clearSession() async {
    await _storage.delete(key: 'access');
    await _storage.delete(key: 'refresh');
  }

  Future<void> _refresh() async {
    final refresh = await _storage.read(key: 'refresh');
    if (refresh == null) {
      throw const ApiException(
        'La sesión ha terminado. Inicia sesión nuevamente.',
        401,
      );
    }
    try {
      final data = await _request(
        'POST',
        '/auth/refresh',
        body: {'refresh_token': refresh},
      );
      await _saveTokens(data);
    } on ApiException catch (error) {
      if (error.statusCode == 401) await _clearSession();
      rethrow;
    }
  }

  Future<bool> hasSession() async =>
      await _storage.read(key: 'refresh') != null;

  Future<void> login(String email, String password) async {
    final data = await _request(
      'POST',
      '/auth/login',
      body: {
        'email': email,
        'password': password,
        'platform': 'flutter',
        'device_name': 'Cowsmo Android',
      },
    );
    await _saveTokens(data);
  }

  Future<Map<String, dynamic>> register(
    String email,
    String password,
    String username,
    String displayName,
  ) async {
    return _request(
      'POST',
      '/auth/register',
      body: {
        'email': email,
        'password': password,
        'username': username,
        'display_name': displayName,
      },
    );
  }

  Future<Map<String, dynamic>> me() =>
      _request('GET', '/auth/me', authenticated: true);
  Future<Map<String, dynamic>> profile() =>
      _request('GET', '/profiles/me', authenticated: true);
  Future<File> _wikiCacheFile() async {
    final directory = await _wikiCacheDirectory();
    await directory.create(recursive: true);
    return File('${directory.path}${Platform.pathSeparator}cowsmo-wiki.json');
  }

  bool _isWikiList(Object? value) =>
      value is Map<String, dynamic> &&
      value['items'] is List &&
      (value['items'] as List).every(
        (item) => item is Map<String, dynamic> && item['title'] is String,
      );

  Future<void> _saveWiki(Map<String, dynamic> data) async {
    final file = await _wikiCacheFile();
    final temporary = File('${file.path}.tmp');
    await temporary.writeAsString(
      jsonEncode({'api': _baseUrl, 'data': data}),
      flush: true,
    );
    await temporary.rename(file.path);
  }

  Future<Map<String, dynamic>?> _savedWiki() async {
    final file = await _wikiCacheFile();
    if (!await file.exists()) return null;
    final decoded = jsonDecode(await file.readAsString());
    if (decoded is! Map<String, dynamic> ||
        decoded['api'] != _baseUrl ||
        !_isWikiList(decoded['data'])) {
      throw const FormatException(
        'La copia guardada de la Wiki no es válida para este servidor.',
      );
    }
    return {...(decoded['data'] as Map<String, dynamic>), '_offline': true};
  }

  Future<Map<String, dynamic>> wiki() =>
      _wikiInFlight ??= _loadWiki().whenComplete(() => _wikiInFlight = null);

  Future<Map<String, dynamic>> _loadWiki() async {
    Map<String, dynamic> data;
    try {
      data = await _request('GET', '/wiki/articles');
    } on ApiException catch (error) {
      if (![502, 503, 504].contains(error.statusCode)) rethrow;
      return await _savedWiki() ?? (throw error);
    } on SocketException catch (error) {
      return await _savedWiki() ?? (throw error);
    } on TimeoutException catch (error) {
      return await _savedWiki() ?? (throw error);
    } on http.ClientException catch (error) {
      return await _savedWiki() ?? (throw error);
    }
    if (!_isWikiList(data)) {
      throw const FormatException(
        'El servidor devolvió un catálogo Wiki no válido.',
      );
    }
    try {
      await _saveWiki(data);
    } on FileSystemException catch (error) {
      debugPrint('No se pudo guardar la Wiki sin conexión: $error');
      return {...data, '_cacheWarning': true};
    } on PlatformException catch (error) {
      debugPrint('No se pudo guardar la Wiki sin conexión: $error');
      return {...data, '_cacheWarning': true};
    } on MissingPluginException catch (error) {
      debugPrint('No se pudo guardar la Wiki sin conexión: $error');
      return {...data, '_cacheWarning': true};
    } on MissingPlatformDirectoryException catch (error) {
      debugPrint('No se pudo guardar la Wiki sin conexión: $error');
      return {...data, '_cacheWarning': true};
    }
    return data;
  }

  Future<Map<String, dynamic>> getData(
    String path, {
    bool listResponse = false,
  }) => _request('GET', path, authenticated: true, listResponse: listResponse);

  String _notificationScope(String userId) => jsonEncode([_baseUrl, userId]);

  Future<File> _activityCacheFile() async {
    final directory = await _activityCacheDirectory();
    await directory.create(recursive: true);
    return File(
      '${directory.path}${Platform.pathSeparator}cowsmo-offline-activity.json',
    );
  }

  Future<T> _withOfflineFile<T>(Future<T> Function(File file) operation) async {
    final result = Completer<T>();
    _offlineFileWrites = _offlineFileWrites.catchError((Object _) {}).then((
      _,
    ) async {
      try {
        result.complete(await operation(await _activityCacheFile()));
      } catch (error, stackTrace) {
        result.completeError(error, stackTrace);
      }
    });
    return result.future;
  }

  Future<Map<String, dynamic>> _readOfflineFile(File file) async {
    if (!await file.exists()) return {'scopes': <String, dynamic>{}};
    final decoded = jsonDecode(await file.readAsString());
    if (decoded is! Map<String, dynamic> || decoded['scopes'] is! Map) {
      throw const FormatException('La copia de actividad no es válida.');
    }
    return decoded;
  }

  bool _isActivityList(Object? value) =>
      value is Map<String, dynamic> &&
      value['items'] is List &&
      (value['items'] as List).every(
        (item) => item is Map<String, dynamic> && item['id'] is String,
      );

  Future<void> _writeOfflineScopes(
    File file,
    Map<String, dynamic> scopes,
  ) async {
    final temporary = File('${file.path}.tmp');
    await temporary.writeAsString(jsonEncode({'scopes': scopes}), flush: true);
    await temporary.rename(file.path);
  }

  Future<Map<String, dynamic>?> _savedActivity(String scope) =>
      _withOfflineFile((file) async {
        final saved = await _readOfflineFile(file);
        final scopes = saved['scopes'] as Map;
        final account = scopes[scope];
        final data = account is Map ? account['activity'] : null;
        if (data == null) return null;
        if (!_isActivityList(data)) {
          throw const FormatException(
            'La copia de actividad no es válida para esta cuenta.',
          );
        }
        return Map<String, dynamic>.from(data as Map<String, dynamic>);
      });

  Future<List<Map<String, dynamic>>> queuedNotificationReads(String userId) =>
      _withOfflineFile((file) async {
        final saved = await _readOfflineFile(file);
        final scopes = saved['scopes'] as Map;
        final account = scopes[_notificationScope(userId)];
        final queue = account is Map ? account['queue'] : null;
        if (queue == null) return <Map<String, dynamic>>[];
        if (queue is! List ||
            queue.any(
              (item) =>
                  item is! Map<String, dynamic> ||
                  item['id'] is! String ||
                  !['pending', 'review'].contains(item['state']),
            )) {
          throw const FormatException(
            'La cola de notificaciones guardada no es válida.',
          );
        }
        return queue
            .map(
              (item) => Map<String, dynamic>.from(item as Map<String, dynamic>),
            )
            .toList();
      });

  Future<void> _saveActivity(String scope, Map<String, dynamic> data) =>
      _withOfflineFile((file) async {
        final saved = await _readOfflineFile(file);
        final scopes = Map<String, dynamic>.from(saved['scopes'] as Map);
        final current = scopes[scope] is Map
            ? Map<String, dynamic>.from(scopes[scope] as Map)
            : <String, dynamic>{};
        current['activity'] = data;
        scopes[scope] = current;
        await _writeOfflineScopes(file, scopes);
      });

  Future<void> _enqueueNotificationRead(String scope, String id) =>
      _withOfflineFile((file) async {
        final saved = await _readOfflineFile(file);
        final scopes = Map<String, dynamic>.from(saved['scopes'] as Map);
        final current = scopes[scope] is Map
            ? Map<String, dynamic>.from(scopes[scope] as Map)
            : <String, dynamic>{};
        final queue = current['queue'] is List
            ? List<dynamic>.from(current['queue'] as List)
            : <dynamic>[];
        if (!queue.any((item) => item is Map && item['id'] == id)) {
          queue.add({'id': id, 'state': 'pending'});
        }
        current['queue'] = queue;
        scopes[scope] = current;
        await _writeOfflineScopes(file, scopes);
      });

  Future<void> _removeQueuedNotification(String scope, String id) =>
      _updateQueuedNotification(scope, id, null);

  Future<void> _flagQueuedNotification(String scope, String id, String error) =>
      _updateQueuedNotification(scope, id, {
        'id': id,
        'state': 'review',
        'error': error,
      });

  Future<void> _updateQueuedNotification(
    String scope,
    String id,
    Map<String, dynamic>? replacement,
  ) => _withOfflineFile((file) async {
    final saved = await _readOfflineFile(file);
    final scopes = Map<String, dynamic>.from(saved['scopes'] as Map);
    final current = scopes[scope] is Map
        ? Map<String, dynamic>.from(scopes[scope] as Map)
        : <String, dynamic>{};
    final queue = current['queue'] is List
        ? List<dynamic>.from(current['queue'] as List)
        : <dynamic>[];
    final index = queue.indexWhere((item) => item is Map && item['id'] == id);
    if (replacement == null) {
      if (index >= 0) queue.removeAt(index);
    } else if (index >= 0 && queue[index]['state'] == 'pending') {
      queue[index] = replacement;
    }
    current['queue'] = queue;
    scopes[scope] = current;
    await _writeOfflineScopes(file, scopes);
  });

  Future<Map<String, dynamic>> activityCenter(String userId) async {
    if (userId.isEmpty) {
      throw const ApiException('No se pudo verificar la cuenta activa.', 0);
    }
    final scope = _notificationScope(userId);
    String? syncError;
    try {
      await syncNotificationReads(userId);
    } catch (error) {
      syncError = '$error';
    }
    try {
      final account = await me();
      if (account['id'] != userId) {
        throw const ApiException(
          'La cuenta activa no coincide con la actividad solicitada.',
          0,
        );
      }
      final data = await getData('/activity-center');
      if (!_isActivityList(data)) {
        throw const FormatException('La respuesta de actividad no es válida.');
      }
      await _saveActivity(scope, data);
      return {
        ...data,
        '_queuedNotifications': await queuedNotificationReads(userId),
        '_syncError': ?syncError,
      };
    } on ApiException catch (error) {
      if (![502, 503, 504].contains(error.statusCode)) rethrow;
      return _offlineActivity(scope, userId, syncError, error);
    } on SocketException catch (error) {
      return _offlineActivity(scope, userId, syncError, error);
    } on TimeoutException catch (error) {
      return _offlineActivity(scope, userId, syncError, error);
    } on http.ClientException catch (error) {
      return _offlineActivity(scope, userId, syncError, error);
    }
  }

  Future<Map<String, dynamic>> _offlineActivity(
    String scope,
    String userId,
    String? syncError,
    Object cause,
  ) async {
    final activity = await _savedActivity(scope);
    if (activity == null) {
      throw ApiException(
        'No hay una copia de actividad disponible sin conexión: $cause',
        0,
      );
    }
    return {
      ...activity,
      '_offline': true,
      '_queuedNotifications': await queuedNotificationReads(userId),
      '_syncError': ?syncError,
    };
  }

  Future<String?> markNotificationRead(String userId, String id) async {
    if (userId.isEmpty || id.isEmpty) {
      throw const FormatException(
        'La notificación no tiene identificador válido.',
      );
    }
    await _enqueueNotificationRead(_notificationScope(userId), id);
    return syncNotificationReads(userId);
  }

  Future<String?> syncNotificationReads(String userId) async {
    if (userId.isEmpty) return 'No se pudo verificar la cuenta activa.';
    final scope = _notificationScope(userId);
    try {
      final queue = await queuedNotificationReads(userId);
      final pending = queue.where((entry) => entry['state'] == 'pending');
      if (pending.isEmpty) return null;
      final account = await me();
      if (account['id'] != userId) {
        return 'La cuenta activa cambió; las notificaciones siguen pendientes.';
      }
      final token = await _storage.read(key: 'access');
      if (token == null) {
        return 'La sesión terminó; las notificaciones siguen pendientes.';
      }
      String? reviewError;
      for (final item in pending) {
        final id = item['id'] as String;
        try {
          await _request(
            'PATCH',
            '/notifications/${Uri.encodeComponent(id)}/read',
            authenticated: true,
            expectedAccessToken: token,
          );
          await _removeQueuedNotification(scope, id);
        } on ApiException catch (error) {
          if (error.statusCode >= 400 &&
              error.statusCode < 500 &&
              ![401, 403, 408, 429].contains(error.statusCode)) {
            await _flagQueuedNotification(scope, id, error.message);
            reviewError ??= error.message;
            continue;
          }
          return error.message;
        } catch (error) {
          return '$error';
        }
      }
      final remaining = await queuedNotificationReads(userId);
      reviewError ??= remaining
          .where((entry) => entry['state'] == 'review')
          .map((entry) => entry['error'])
          .whereType<String>()
          .firstOrNull;
      return reviewError;
    } catch (error) {
      return '$error';
    }
  }

  Future<void> discardNotificationRead(String userId, String id) async {
    if (userId.isEmpty || id.isEmpty) {
      throw const FormatException(
        'La notificación no tiene identificador válido.',
      );
    }
    await _removeQueuedNotification(_notificationScope(userId), id);
  }

  Future<Map<String, dynamic>> sendData(
    String method,
    String path, {
    Map<String, dynamic>? body,
  }) => _request(method, path, body: body, authenticated: true);

  Future<void> logout() async {
    final refresh = await _storage.read(key: 'refresh');
    try {
      if (refresh != null) {
        await _request(
          'POST',
          '/auth/logout',
          body: {'refresh_token': refresh},
        );
      }
    } finally {
      await _clearSession();
    }
  }

  void close() {
    _closed = true;
    _generation++;
    _reconnect?.cancel();
    _ping?.cancel();
    _socket?.close();
    _events.close();
    _client.close();
  }
}
