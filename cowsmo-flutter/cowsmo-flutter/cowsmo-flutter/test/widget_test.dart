import 'dart:convert';
import 'dart:async';
import 'dart:io';

import 'package:cowsmo_mobile/api.dart';
import 'package:cowsmo_mobile/main.dart';
import 'package:cowsmo_mobile/screens.dart';
import 'package:cowsmo_mobile/social_forms.dart';
import 'package:flutter/material.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

void main() {
  setUp(() => FlutterSecureStorage.setMockInitialValues({}));

  testWidgets('Un visitante puede consultar y filtrar la Wiki', (tester) async {
    final api = CowsmoApi(
      wikiCacheDirectory: () async =>
          throw const FileSystemException('No disponible'),
      client: MockClient((request) async {
        expect(request.url.path, '/api/v1/wiki/articles');
        return http.Response(
          jsonEncode({
            'items': [
              {
                'id': '1',
                'title': 'Verdalia',
                'category': 'Mundos',
                'content': 'Planeta verde',
                'details': {'inhabitants': 'Moo-ry y sus amigos'},
              },
              {
                'id': '2',
                'title': 'Moo-ry',
                'category': 'Personajes',
                'content': 'Guardiana',
              },
            ],
          }),
          200,
        );
      }),
    );
    await tester.pumpWidget(MaterialApp(home: WikiPage(api: api)));
    await tester.pumpAndSettle();
    expect(
      find.text('No se pudo guardar la Wiki para consultarla sin conexión.'),
      findsOneWidget,
    );
    expect(find.text('Verdalia'), findsOneWidget);
    expect(find.text('Moo-ry'), findsNothing);
    await tester.ensureVisible(find.text('Ver detalles completos'));
    await tester.tap(find.text('Ver detalles completos'));
    await tester.pumpAndSettle();
    expect(find.text('Moo-ry y sus amigos'), findsOneWidget);
    await tester.tap(find.text('Personajes'));
    await tester.pumpAndSettle();
    expect(find.text('Moo-ry'), findsOneWidget);
    expect(find.text('Verdalia'), findsNothing);
    api.close();
  });

  testWidgets('La Wiki muestra cuándo usa la copia sin conexión', (
    tester,
  ) async {
    final api = OfflineWikiApi();
    await tester.pumpWidget(MaterialApp(home: WikiPage(api: api)));
    await tester.pumpAndSettle();
    expect(
      find.text(
        'Sin conexión: estás viendo la última copia guardada de la Wiki.',
      ),
      findsOneWidget,
    );
    expect(find.text('Verdalia'), findsOneWidget);
    api.close();
  });

  testWidgets('Social muestra imágenes locales y fotos integradas', (
    tester,
  ) async {
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: Center(
            child: SizedBox(
              width: 200,
              child: Column(
                children: [
                  SocialPostImage(url: '/assets/social/reciclaje.webp'),
                  SocialPostImage(
                    url: 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/lL8AAAAASUVORK5CYII=',
                  ),
                  SocialPostImage(url: 'data:image/png;base64,%%'),
                ],
              ),
            ),
          ),
        ),
      ),
    );
    await tester.pump();
    final images = tester.widgetList<Image>(find.byType(Image)).toList();
    expect(images[0].image, isA<AssetImage>());
    expect(images[1].image, isA<MemoryImage>());
    expect(images[0].fit, BoxFit.contain);
    expect(images[1].fit, BoxFit.contain);
    expect(
      tester.getSize(find.byType(SocialPostImage).first),
      const Size(200, 200),
    );
    expect(find.text('Imagen no disponible'), findsOneWidget);
  });

  testWidgets('Inicio muestra datos reales y abre accesos rápidos', (
    tester,
  ) async {
    final api = CowsmoApi(
      wikiCacheDirectory: () async =>
          throw const FileSystemException('No disponible'),
      client: MockClient((request) async {
        final response = switch (request.url.path) {
          '/api/v1/profiles/me' => {'display_name': 'Explorador'},
          '/api/v1/game/progress' => {
            'completed_levels': ['one', 'two'],
            'total_play_time_seconds': 180,
          },
          '/api/v1/notifications' => {'total': 4},
          '/api/v1/wiki/articles' => {'items': []},
          '/api/v1/favorites' => {'items': []},
          _ => <String, dynamic>{},
        };
        return http.Response(jsonEncode(response), 200);
      }),
    );
    await tester.pumpWidget(
      MaterialApp(
        home: HomePage(
          api: api,
          user: const {'id': 'test', 'role': 'user'},
          onSignOut: () async {},
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('¡Hola, Explorador!'), findsOneWidget);
    expect(find.text('2'), findsOneWidget);
    expect(find.text('3 min'), findsOneWidget);
    expect(find.text('4'), findsOneWidget);
    await tester.scrollUntilVisible(
      find.text('Favoritos'),
      200,
      scrollable: find.byType(Scrollable).first,
    );
    await tester.tap(find.text('Favoritos'));
    await tester.pumpAndSettle();
    expect(find.text('No hay elementos para mostrar.'), findsOneWidget);
    api.close();
  });

  testWidgets('El tema guardado se aplica y se restaura en la aplicación', (
    tester,
  ) async {
    tester.platformDispatcher.platformBrightnessTestValue = Brightness.dark;
    addTearDown(tester.platformDispatcher.clearPlatformBrightnessTestValue);
    final api = ThemeTestApi('dark');
    await tester.pumpWidget(CowsmoApp(api: api));
    await tester.pumpAndSettle();
    expect(
      tester.widget<MaterialApp>(find.byType(MaterialApp)).themeMode,
      ThemeMode.dark,
    );

    await tester.tap(find.byTooltip('Open navigation menu'));
    await tester.pumpAndSettle();
    await tester.scrollUntilVisible(
      find.text('Configuración'),
      200,
      scrollable: find.descendant(
        of: find.byType(Drawer),
        matching: find.byType(Scrollable),
      ),
    );
    await tester.tap(find.text('Configuración'));
    await tester.pumpAndSettle();
    await tester.tap(find.byType(DropdownButtonFormField<String>));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Claro').last);
    await tester.pumpAndSettle();
    await tester.tap(find.text('Guardar preferencias'));
    await tester.pumpAndSettle();
    expect(api.preference, 'light');
    expect(
      tester.widget<MaterialApp>(find.byType(MaterialApp)).themeMode,
      ThemeMode.light,
    );
    expect(
      Theme.of(tester.element(find.text('Guardar preferencias'))).brightness,
      Brightness.light,
    );

    await tester.pumpWidget(const SizedBox.shrink());
    final restored = ThemeTestApi(api.preference);
    await tester.pumpWidget(CowsmoApp(api: restored));
    await tester.pumpAndSettle();
    expect(
      tester.widget<MaterialApp>(find.byType(MaterialApp)).themeMode,
      ThemeMode.light,
    );

    await tester.tap(find.byTooltip('Open navigation menu'));
    await tester.pumpAndSettle();
    await tester.scrollUntilVisible(
      find.text('Configuración'),
      200,
      scrollable: find.descendant(
        of: find.byType(Drawer),
        matching: find.byType(Scrollable),
      ),
    );
    await tester.tap(find.text('Configuración'));
    await tester.pumpAndSettle();
    await tester.tap(find.byType(DropdownButtonFormField<String>));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Sistema').last);
    await tester.pumpAndSettle();
    restored.failSave = true;
    await tester.tap(find.text('Guardar preferencias'));
    await tester.pumpAndSettle();
    expect(find.textContaining('No se pudo guardar:'), findsOneWidget);
    expect(
      tester.widget<MaterialApp>(find.byType(MaterialApp)).themeMode,
      ThemeMode.light,
    );
    restored.failSave = false;
    await tester.tap(find.text('Guardar preferencias'));
    await tester.pumpAndSettle();
    expect(
      tester.widget<MaterialApp>(find.byType(MaterialApp)).themeMode,
      ThemeMode.system,
    );
    expect(
      Theme.of(tester.element(find.text('Guardar preferencias'))).brightness,
      Brightness.dark,
    );
  });

  test(
    'La Wiki recupera su copia sin conexión y la limita al servidor',
    () async {
      final directory = Directory('test/.wiki_cache_test');
      if (await directory.exists()) await directory.delete(recursive: true);
      await directory.create(recursive: true);
      var online = true;
      var status = 200;
      final api = CowsmoApi(
        baseUrl: 'http://example.test/api/v1',
        wikiCacheDirectory: () async => directory,
        client: MockClient((_) async {
          if (!online) throw http.ClientException('Sin conexión');
          if (status != 200) {
            return http.Response(jsonEncode({'detail': 'Error'}), status);
          }
          return http.Response(
            jsonEncode({
              'items': [
                {'title': 'Verdalia', 'category': 'Mundos'},
              ],
            }),
            200,
          );
        }),
      );
      final otherApi = CowsmoApi(
        baseUrl: 'http://other.test/api/v1',
        wikiCacheDirectory: () async => directory,
        client: MockClient(
          (_) async => throw http.ClientException('Sin conexión'),
        ),
      );
      try {
        expect((await api.wiki())['_offline'], isNull);
        expect((await api.wiki())['_offline'], isNull);
        status = 503;
        expect((await api.wiki())['_offline'], isTrue);
        status = 401;
        await expectLater(api.wiki(), throwsA(isA<ApiException>()));
        status = 200;
        online = false;
        final cached = await api.wiki();
        expect(cached['_offline'], isTrue);
        expect((cached['items'] as List).single['title'], 'Verdalia');
        await expectLater(otherApi.wiki(), throwsFormatException);
      } finally {
        api.close();
        otherApi.close();
        final file = File(
          '${directory.path}${Platform.pathSeparator}cowsmo-wiki.json',
        );
        if (await file.exists()) await file.delete();
        final temporary = File('${file.path}.tmp');
        if (await temporary.exists()) await temporary.delete();
        await directory.delete();
      }
    },
  );

  test(
    'La actividad se conserva offline y sincroniza lecturas por cuenta',
    () async {
      FlutterSecureStorage.setMockInitialValues({
        'access': 'account-a-token',
        'refresh': 'account-a-refresh',
      });
      final directory = Directory('test/.activity_cache_test');
      if (await directory.exists()) await directory.delete(recursive: true);
      await directory.create(recursive: true);
      var online = true;
      var readRequests = 0;
      final api = CowsmoApi(
        baseUrl: 'http://example.test/api/v1',
        activityCacheDirectory: () async => directory,
        client: MockClient((request) async {
          if (!online) throw http.ClientException('Sin conexión');
          if (request.url.path.endsWith('/auth/me')) {
            return http.Response(jsonEncode({'id': 'account-a'}), 200);
          }
          if (request.url.path.endsWith('/activity-center')) {
            return http.Response(
              jsonEncode({
                'items': [
                  {
                    'id': 'notification-1',
                    'kind': 'notification',
                    'title': 'Aviso',
                    'read': false,
                  },
                ],
                'total': 1,
              }),
              200,
            );
          }
          if (request.url.path.endsWith(
            '/notifications/notification-1/read',
          )) {
            readRequests++;
            return http.Response('{}', 200);
          }
          fail('Petición inesperada: ${request.url}');
        }),
      );
      try {
        expect((await api.activityCenter('account-a'))['_offline'], isNull);
        online = false;
        expect(
          await api.markNotificationRead('account-a', 'notification-1'),
          isNotNull,
        );
        expect(
          (await api.queuedNotificationReads('account-a')).single['state'],
          'pending',
        );
        expect(await api.queuedNotificationReads('account-b'), isEmpty);
        final offlineActivity = await api.activityCenter('account-a');
        expect(offlineActivity['_offline'], isTrue);
        expect(offlineActivity['items'], hasLength(1));
        expect(offlineActivity['_queuedNotifications'], hasLength(1));
        await expectLater(
          api.activityCenter('account-b'),
          throwsA(isA<ApiException>()),
        );

        online = true;
        expect(await api.syncNotificationReads('account-a'), isNull);
        expect(await api.queuedNotificationReads('account-a'), isEmpty);
        expect(readRequests, 1);
      } finally {
        api.close();
        await directory.delete(recursive: true);
      }
    },
  );

  test('Las lecturas offline inválidas requieren revisión', () async {
    FlutterSecureStorage.setMockInitialValues({
      'access': 'account-a-token',
      'refresh': 'account-a-refresh',
    });
    final directory = Directory('test/.activity_review_test');
    if (await directory.exists()) await directory.delete(recursive: true);
    await directory.create(recursive: true);
    final api = CowsmoApi(
      baseUrl: 'http://example.test/api/v1',
      activityCacheDirectory: () async => directory,
      client: MockClient((request) async {
        if (request.url.path.endsWith('/auth/me')) {
          return http.Response(jsonEncode({'id': 'account-a'}), 200);
        }
        return http.Response(
          jsonEncode({'detail': 'Notificación inexistente'}),
          404,
        );
      }),
    );
    try {
      final error = await api.markNotificationRead(
        'account-a',
        'missing-notification',
      );
      expect(error, 'Notificación inexistente');
      final queued = await api.queuedNotificationReads('account-a');
      expect(queued.single['state'], 'review');
      expect(queued.single['error'], 'Notificación inexistente');
    } finally {
      api.close();
      await directory.delete(recursive: true);
    }
  });

  test('Renueva credenciales vencidas antes de consultar el perfil', () async {
    FlutterSecureStorage.setMockInitialValues({
      'access': 'expired',
      'refresh': 'old',
    });
    var refreshCalls = 0;
    final api = CowsmoApi(
      client: MockClient((request) async {
        if (request.url.path.endsWith('/auth/refresh')) {
          refreshCalls++;
          expect(jsonDecode(request.body)['refresh_token'], 'old');
          return http.Response(
            jsonEncode({'access_token': 'new', 'refresh_token': 'next'}),
            200,
          );
        }
        if (request.headers['Authorization'] == 'Bearer expired') {
          return http.Response(jsonEncode({'detail': 'Token expirado'}), 401);
        }
        expect(request.headers['Authorization'], 'Bearer new');
        return http.Response(jsonEncode({'display_name': 'Explorador'}), 200);
      }),
    );
    expect((await api.profile())['display_name'], 'Explorador');
    expect(refreshCalls, 1);
    expect(await const FlutterSecureStorage().read(key: 'refresh'), 'next');
    api.close();
  });

  test('Inicia y cierra sesión con el backend', () async {
    final api = CowsmoApi(
      client: MockClient((request) async {
        if (request.url.path.endsWith('/auth/login')) {
          expect(jsonDecode(request.body)['platform'], 'flutter');
          return http.Response(
            jsonEncode({'access_token': 'access', 'refresh_token': 'refresh'}),
            200,
          );
        }
        expect(request.url.path, '/api/v1/auth/logout');
        expect(jsonDecode(request.body)['refresh_token'], 'refresh');
        return http.Response(jsonEncode({'message': 'ok'}), 200);
      }),
    );
    await api.login('player@example.com', 'password');
    expect(await api.hasSession(), isTrue);
    await api.logout();
    expect(await api.hasSession(), isFalse);
    api.close();
  });

  test('El registro espera verificación de correo antes de iniciar sesión', () async {
    final api = CowsmoApi(
      client: MockClient((request) async {
        expect(request.method, 'POST');
        expect(request.url.path, '/api/v1/auth/register');
        return http.Response(
          jsonEncode({
            'message': 'Cuenta creada; el servidor de correo aceptó la solicitud de verificación.',
            'email_verification_required': true,
          }),
          201,
        );
      }),
    );
    final response = await api.register(
      'player@example.com',
      'a-strong-password',
      'player_one',
      'Explorador',
    );
    expect(response['email_verification_required'], isTrue);
    expect(await api.hasSession(), isFalse);
    api.close();
  });

  testWidgets('El menú cambia según el rol y abre los datos del jugador', (
    tester,
  ) async {
    final api = CowsmoApi(
      client: MockClient((request) async {
        if (request.url.path == '/api/v1/profiles/me') {
          return http.Response(jsonEncode({'display_name': 'Explorador'}), 200);
        }
        if (request.url.path == '/api/v1/achievements') {
          return http.Response(
            jsonEncode({
              'items': [
                {'name': 'Guardiana'},
              ],
            }),
            200,
          );
        }
        return http.Response('{}', 200);
      }),
    );
    await tester.pumpWidget(
      MaterialApp(
        home: HomePage(
          api: api,
          user: const {'role': 'user'},
          onSignOut: () async {},
        ),
      ),
    );
    await tester.pumpAndSettle();
    await tester.tap(find.byTooltip('Open navigation menu'));
    await tester.pumpAndSettle();
    expect(find.text('Social'), findsOneWidget);
    expect(find.text('Administración'), findsNothing);
    await tester.tap(find.text('Logros'));
    await tester.pumpAndSettle();
    expect(find.text('Guardiana'), findsOneWidget);
    expect(
      menuForRole(true).map((item) => item.label),
      contains('Administración'),
    );
    expect(
      menuForRole(true).map((item) => item.label),
      isNot(contains('Social')),
    );
    api.close();
  });

  test('La API admite la lista de usuarios administrativos', () async {
    final api = CowsmoApi(
      client: MockClient(
        (request) async => http.Response(
          jsonEncode([
            {'email': 'usuario@example.com'},
          ]),
          200,
        ),
      ),
    );
    final result = await api.getData('/admin/users', listResponse: true);
    expect((result['items'] as List).single['email'], 'usuario@example.com');
    api.close();
  });

  test(
    'WebSocket autentica en el primer mensaje sin enviar el token en la URL',
    () async {
    FlutterSecureStorage.setMockInitialValues({
      'access': 'token-test',
      'refresh': 'refresh',
    });
    final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
    final requestReceived = Completer<Uri>();
    final authenticationReceived = Completer<Map<String, dynamic>>();
    final socketClosed = Completer<void>();
    server.listen((request) async {
      requestReceived.complete(request.uri);
      final socket = await WebSocketTransformer.upgrade(request);
      socket.listen((message) {
        if (authenticationReceived.isCompleted) return;
        final decoded = jsonDecode(message as String) as Map<String, dynamic>;
        authenticationReceived.complete(decoded);
        socket.add(
          jsonEncode({'type': 'private.before-authentication'}),
        );
        socket.add(jsonEncode({'type': 'authenticated', 'role': 'user'}));
        socket.add(
          jsonEncode({'type': 'social.comments.changed', 'post_id': 'post-1'}),
        );
      }, onDone: () => socketClosed.complete());
    });
    final api = CowsmoApi(
      baseUrl: 'http://127.0.0.1:${server.port}/api/v1',
      client: MockClient(
        (request) async =>
            http.Response(jsonEncode({'id': 'user', 'role': 'user'}), 200),
      ),
    );
    final event = api.events.firstWhere(
      (event) => event['type'] == 'social.comments.changed',
    );
      final receivedEvents = <Map<String, dynamic>>[];
      final subscription = api.events.listen(receivedEvents.add);
    api.startRealtime(authenticated: true);
    final uri = await requestReceived.future.timeout(
      const Duration(seconds: 5),
    );
    expect(uri.path, '/ws');
      expect(uri.queryParameters, isEmpty);
      expect(await authenticationReceived.future, {
        'type': 'authenticate',
        'token': 'token-test',
      });
    expect(
      (await event.timeout(const Duration(seconds: 5)))['post_id'],
      'post-1',
    );
      expect(
        receivedEvents.any(
          (event) => event['type'] == 'private.before-authentication',
        ),
        isFalse,
      );
    api.close();
      await subscription.cancel();
    await socketClosed.future.timeout(const Duration(seconds: 5));
    await server.close(force: true);
  });

  testWidgets('Publicación usa ubicación válida y privacidad seleccionada', (
    tester,
  ) async {
    Map<String, dynamic>? sent;
    final api = CowsmoApi(
      client: MockClient((request) async {
        if (request.method == 'GET') {
          return http.Response(
            jsonEncode({
              'countries': [
                {
                  'name': 'México',
                  'regions': ['Puebla'],
                },
              ],
            }),
            200,
          );
        }
        sent = jsonDecode(request.body) as Map<String, dynamic>;
        expect(request.url.path, '/api/v1/social/posts');
        return http.Response(
          jsonEncode({'moderation_message': 'Publicada'}),
          201,
        );
      }),
    );
    await tester.pumpWidget(
      MaterialApp(home: PostEditor(api: api, admin: false)),
    );
    await tester.pumpAndSettle();
    await tester.tap(find.text('País'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('México').last);
    await tester.pumpAndSettle();
    await tester.tap(find.text('Región'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Puebla').last);
    await tester.pumpAndSettle();
    await tester.enterText(
      find.widgetWithText(TextFormField, 'Categoría'),
      'Reciclaje',
    );
    await tester.enterText(
      find.widgetWithText(TextFormField, 'Contenido'),
      'Cuidemos el planeta',
    );
    await tester.scrollUntilVisible(
      find.text('Guardar'),
      250,
      scrollable: find.byType(Scrollable).first,
    );
    await tester.tap(find.text('Guardar'));
    await tester.pumpAndSettle();
    expect(sent?['country'], 'México');
    expect(sent?['region'], 'Puebla');
    expect(sent?['privacy'], 'public');
    api.close();
  });

  for (final replacement in [null, 'https://example.com/nueva.png']) {
    testWidgets(
      replacement == null
          ? 'Editar conserva una imagen integrada'
          : 'Editar permite reemplazar una imagen integrada',
      (tester) async {
        Map<String, dynamic>? sent;
        final api = CowsmoApi(
          client: MockClient((request) async {
            if (request.method == 'GET') {
              return http.Response(
                jsonEncode({
                  'countries': [
                    {
                      'name': 'México',
                      'regions': ['Puebla'],
                    },
                  ],
                }),
                200,
              );
            }
            expect(request.method, 'PATCH');
            expect(request.url.path, '/api/v1/social/posts/post-1');
            sent = jsonDecode(request.body) as Map<String, dynamic>;
            return http.Response('{}', 200);
          }),
        );
        await tester.pumpWidget(
          MaterialApp(
            home: PostEditor(
              api: api,
              admin: false,
              post: const {
                'id': 'post-1',
                'country': 'México',
                'region': 'Puebla',
                'category': 'Reciclaje',
                'content': 'Cuidemos el planeta',
                'media_url': 'data:image/png;base64,AAAA',
              },
            ),
          ),
        );
        await tester.pumpAndSettle();
        if (replacement != null) {
          await tester.scrollUntilVisible(
            find.widgetWithText(TextFormField, 'URL de imagen (opcional)'),
            250,
            scrollable: find.byType(Scrollable).first,
          );
          await tester.enterText(
            find.widgetWithText(TextFormField, 'URL de imagen (opcional)'),
            replacement,
          );
        }
        await tester.scrollUntilVisible(
          find.text('Guardar'),
          250,
          scrollable: find.byType(Scrollable).first,
        );
        await tester.tap(find.text('Guardar'));
        await tester.pumpAndSettle();
        expect(sent, isNotNull);
        if (replacement == null) {
          expect(sent!.containsKey('media_url'), isFalse);
        } else {
          expect(sent!['media_url'], replacement);
        }
        api.close();
      },
    );
  }
}

class OfflineWikiApi extends CowsmoApi {
  @override
  Future<Map<String, dynamic>> wiki() async => {
    '_offline': true,
    'items': [
      {'title': 'Verdalia', 'category': 'Mundos', 'content': 'Planeta verde'},
    ],
  };
}

class ThemeTestApi extends CowsmoApi {
  ThemeTestApi(this.preference);
  String preference;
  bool failSave = false;

  @override
  Future<bool> hasSession() async => true;
  @override
  Future<Map<String, dynamic>> me() async => {'id': 'user', 'role': 'user'};
  @override
  Future<Map<String, dynamic>> profile() async => {
    'display_name': 'Explorador',
    'preferences': {'theme': preference, 'notifications_enabled': true},
  };
  @override
  Future<Map<String, dynamic>> wiki() async => {'items': []};
  @override
  void startRealtime({required bool authenticated}) {}
  @override
  Future<Map<String, dynamic>> getData(
    String path, {
    bool listResponse = false,
  }) async => path == '/profiles/me' ? profile() : <String, dynamic>{};
  @override
  Future<Map<String, dynamic>> sendData(
    String method,
    String path, {
    Map<String, dynamic>? body,
  }) async {
    if (failSave) throw const ApiException('Sin conexión', 503);
    preference = body!['theme'] as String;
    return {};
  }
}
