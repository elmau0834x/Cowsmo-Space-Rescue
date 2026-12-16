import 'dart:async';

import 'package:flutter/material.dart';

import 'api.dart';
import 'screens.dart';

void main() => runApp(const CowsmoApp());

class CowsmoApp extends StatefulWidget {
  const CowsmoApp({super.key, this.api});
  final CowsmoApi? api;

  @override
  State<CowsmoApp> createState() => _CowsmoAppState();
}

class _CowsmoAppState extends State<CowsmoApp> {
  late final CowsmoApi api = widget.api ?? CowsmoApi();
  Map<String, dynamic>? user;
  bool loading = true;
  String? error;
  ThemeMode themeMode = ThemeMode.system;
  int themeRevision = 0;
  StreamSubscription<Map<String, dynamic>>? events;

  @override
  void initState() {
    super.initState();
    events = api.events.listen((event) {
      if (event['type'] == 'session.expired' && user != null && mounted) {
        setState(() {
          user = null;
          error = 'La sesión ha terminado. Inicia sesión nuevamente.';
          themeMode = ThemeMode.system;
          themeRevision++;
        });
        api.startRealtime(authenticated: false);
        return;
      }
      if (event['type'] == 'data.changed' &&
          event['resource'] == 'account' &&
          user != null) {
        unawaited(syncAccount());
      }
      if (user != null &&
          (event['type'] == 'reconnected' ||
              (event['type'] == 'data.changed' &&
                  event['resource'] == 'profile'))) {
        unawaited(syncTheme());
      }
    });
    restore();
  }

  void applyTheme(String preference) {
    themeRevision++;
    setState(() {
      themeMode = switch (preference) {
        'light' => ThemeMode.light,
        'dark' => ThemeMode.dark,
        _ => ThemeMode.system,
      };
    });
  }

  Future<void> syncTheme() async {
    final revision = ++themeRevision;
    final userId = user?['id'];
    try {
      final profile = await api.profile();
      if (!mounted ||
          user == null ||
          user?['id'] != userId ||
          revision != themeRevision) {
        return;
      }
      final preferences = profile['preferences'];
      final preference = preferences is Map ? preferences['theme'] : null;
      applyTheme(preference is String ? preference : 'system');
    } catch (error) {
      debugPrint('No se pudo actualizar el tema de la cuenta: $error');
    }
  }

  Future<void> syncAccount() async {
    try {
      final account = await api.me();
      if (!mounted || user == null) return;
      if (user!['role'] != account['role']) {
        setState(() => user = account);
        api.startRealtime(authenticated: true);
      }
    } on ApiException catch (error) {
      if (error.statusCode == 401 && mounted) {
        setState(() {
          user = null;
          themeMode = ThemeMode.system;
          themeRevision++;
        });
        api.startRealtime(authenticated: false);
      } else {
        debugPrint('No se pudo actualizar la cuenta: $error');
      }
    } catch (error) {
      debugPrint('No se pudo actualizar la cuenta: $error');
    }
  }

  Future<void> restore() async {
    try {
      if (await api.hasSession()) user = await api.me();
      error = null;
    } catch (e) {
      if (e is! ApiException || e.statusCode != 401) {
        error = 'No se pudo recuperar la sesión: $e';
      }
    } finally {
      if (mounted) {
        setState(() => loading = false);
        api.startRealtime(authenticated: user != null);
        if (user != null) unawaited(syncTheme());
      }
    }
  }

  Future<void> signedIn() async {
    final account = await api.me();
    if (mounted) {
      setState(() => user = account);
      api.startRealtime(authenticated: true);
      unawaited(syncTheme());
    }
  }

  Future<void> signOut() async {
    String? message;
    try {
      await api.logout();
    } catch (e) {
      message =
          'Sesión cerrada en este dispositivo; no se pudo cerrar en el servidor: $e';
    }
    if (!mounted) return;
    setState(() {
      user = null;
      themeMode = ThemeMode.system;
      themeRevision++;
    });
    api.startRealtime(authenticated: false);
    if (message != null) {
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(message)));
    }
  }

  @override
  void dispose() {
    events?.cancel();
    api.close();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    ThemeData theme(Brightness brightness) {
      final dark = brightness == Brightness.dark;
      final scheme = ColorScheme.fromSeed(
        seedColor: const Color(0xff102b45),
        brightness: brightness,
        primary: dark ? const Color(0xffa4cbb3) : const Color(0xff102b45),
        secondary: dark ? const Color(0xffa5cfb0) : const Color(0xff5e916e),
        surface: dark ? const Color(0xff253b43) : const Color(0xfffffdf7),
      );
      return ThemeData(
        useMaterial3: true,
        colorScheme: scheme,
        scaffoldBackgroundColor: dark
            ? const Color(0xff182a30)
            : const Color(0xfff4f0e7),
        appBarTheme: AppBarTheme(
          backgroundColor: dark
              ? const Color(0xff253b43)
              : const Color(0xfffbf9f3),
          foregroundColor: scheme.onSurface,
          centerTitle: false,
        ),
        cardTheme: CardThemeData(
          color: scheme.surface,
          elevation: 1,
          margin: const EdgeInsets.symmetric(vertical: 6),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(17),
            side: BorderSide(
              color: dark ? const Color(0xff45605b) : const Color(0xffe9e1d2),
            ),
          ),
        ),
        inputDecorationTheme: InputDecorationTheme(
          filled: true,
          fillColor: scheme.surface,
          border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
          enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(10),
            borderSide: BorderSide(
              color: dark ? const Color(0xff607670) : const Color(0xffdeded5),
            ),
          ),
        ),
        filledButtonTheme: FilledButtonThemeData(
          style: FilledButton.styleFrom(
            minimumSize: const Size(0, 48),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(11),
            ),
            textStyle: const TextStyle(fontWeight: FontWeight.w800),
          ),
        ),
      );
    }

    return MaterialApp(
      title: 'Cowsmo: Space Rescue',
      debugShowCheckedModeBanner: false,
      theme: theme(Brightness.light),
      darkTheme: theme(Brightness.dark),
      themeMode: themeMode,
      home: loading
          ? const Scaffold(body: Center(child: CircularProgressIndicator()))
          : user == null
          ? LoginPage(api: api, onSignedIn: signedIn, initialError: error)
          : HomePage(
              key: ValueKey('${user!['id']}:${user!['role']}'),
              api: api,
              user: user!,
              onSignOut: signOut,
              onThemeChanged: applyTheme,
            ),
    );
  }
}

class LoginPage extends StatefulWidget {
  const LoginPage({
    super.key,
    required this.api,
    required this.onSignedIn,
    this.initialError,
  });
  final CowsmoApi api;
  final Future<void> Function() onSignedIn;
  final String? initialError;

  @override
  State<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  final form = GlobalKey<FormState>();
  final email = TextEditingController();
  final password = TextEditingController();
  final confirmPassword = TextEditingController();
  final username = TextEditingController();
  final displayName = TextEditingController();
  bool registering = false;
  bool busy = false;
  String? error;
  String? notice;

  @override
  void initState() {
    super.initState();
    error = widget.initialError;
  }

  @override
  void dispose() {
    email.dispose();
    password.dispose();
    confirmPassword.dispose();
    username.dispose();
    displayName.dispose();
    super.dispose();
  }

  Future<void> submit() async {
    if (!form.currentState!.validate()) return;
    setState(() {
      busy = true;
      error = null;
      notice = null;
    });
    try {
      if (registering) {
        final response = await widget.api.register(
          email.text.trim(),
          password.text,
          username.text.trim(),
          displayName.text.trim(),
        );
        if (mounted) {
          setState(() {
            registering = false;
            password.clear();
            confirmPassword.clear();
            notice =
                '${response['message'] ?? 'Cuenta creada.'} '
                'Revisa el correo y completa la verificación antes de iniciar sesión.';
          });
        }
        return;
      } else {
        await widget.api.login(email.text.trim(), password.text);
      }
      await widget.onSignedIn();
    } catch (e) {
      if (mounted) setState(() => error = 'No se pudo continuar: $e');
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xff102b45),
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 520),
              child: Column(
                children: [
                  Image.asset('assets/brand/cowsmo-logo-web.webp', height: 100),
                  const SizedBox(height: 8),
                  Image.asset('assets/brand/moo-ry-web.webp', height: 120),
                  const Text(
                    'Una galaxia por descubrir.',
                    style: TextStyle(
                      fontSize: 24,
                      fontWeight: FontWeight.bold,
                      color: Colors.white,
                    ),
                  ),
                  const Text(
                    'Pequeñas acciones, grandes cambios.',
                    style: TextStyle(color: Color(0xffd6e4e5)),
                  ),
                  const SizedBox(height: 20),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(20),
                      child: Form(
                        key: form,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Text(
                              'TU AVENTURA COMIENZA AQUÍ',
                              style: Theme.of(context).textTheme.labelSmall
                                  ?.copyWith(
                                    color: const Color(0xff78907d),
                                    fontWeight: FontWeight.w900,
                                    letterSpacing: 1.5,
                                  ),
                            ),
                            const SizedBox(height: 8),
                            Text(
                              registering
                                  ? 'Únete a la misión'
                                  : 'Qué bueno verte',
                              style: Theme.of(context).textTheme.headlineSmall,
                            ),
                            Text(
                              registering
                                  ? 'Crea tu cuenta y conserva tu progreso en el universo Cowsmo.'
                                  : 'Inicia sesión para continuar tu misión.',
                            ),
                            const SizedBox(height: 16),
                            if (registering) ...[
                              TextFormField(
                                controller: displayName,
                                decoration: const InputDecoration(
                                  labelText: 'Nombre',
                                ),
                                validator: (v) => v == null || v.trim().isEmpty
                                    ? 'Escribe tu nombre.'
                                    : null,
                              ),
                              const SizedBox(height: 12),
                              TextFormField(
                                controller: username,
                                decoration: const InputDecoration(
                                  labelText: 'Nombre de usuario',
                                ),
                                validator: (v) =>
                                    v == null ||
                                        !RegExp(r'^[a-zA-Z0-9_]{3,30}$')
                                            .hasMatch(v.trim())
                                    ? 'Usa de 3 a 30 letras, números o guiones bajos.'
                                    : null,
                              ),
                              const SizedBox(height: 12),
                            ],
                            TextFormField(
                              controller: email,
                              keyboardType: TextInputType.emailAddress,
                              decoration: const InputDecoration(
                                labelText: 'Correo electrónico',
                              ),
                              validator: (v) => v == null || !v.contains('@')
                                  ? 'Escribe un correo válido.'
                                  : null,
                            ),
                            const SizedBox(height: 12),
                            TextFormField(
                              controller: password,
                              obscureText: true,
                              decoration: const InputDecoration(
                                labelText: 'Contraseña',
                              ),
                              validator: (v) =>
                                  v == null ||
                                      v.isEmpty ||
                                      (registering && v.length < 10)
                                  ? 'Escribe una contraseña válida (mínimo 10 caracteres al registrarte).'
                                  : null,
                            ),
                            if (registering) ...[
                              const SizedBox(height: 12),
                              TextFormField(
                                controller: confirmPassword,
                                obscureText: true,
                                decoration: const InputDecoration(
                                  labelText: 'Confirmar contraseña',
                                ),
                                validator: (value) => value != password.text
                                    ? 'Las contraseñas no coinciden.'
                                    : null,
                              ),
                            ],
                            if (error != null)
                              Padding(
                                padding: const EdgeInsets.only(top: 12),
                                child: Text(
                                  error!,
                                  style: TextStyle(
                                    color: Theme.of(context).colorScheme.error,
                                  ),
                                ),
                              ),
                            if (notice != null)
                              Padding(
                                padding: const EdgeInsets.only(top: 12),
                                child: Text(
                                  notice!,
                                  style: TextStyle(
                                    color: Theme.of(context).colorScheme.primary,
                                  ),
                                ),
                              ),
                            const SizedBox(height: 16),
                            FilledButton(
                              onPressed: busy ? null : submit,
                              child: Text(
                                busy
                                    ? 'Conectando...'
                                    : registering
                                    ? 'Crear cuenta'
                                    : 'Entrar a Cowsmo',
                              ),
                            ),
                            TextButton(
                              onPressed: busy
                                  ? null
                                  : () => setState(() {
                                      registering = !registering;
                                      error = null;
                                    }),
                              child: Text(
                                registering
                                    ? 'Ya tengo cuenta'
                                    : 'Crear cuenta',
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                  TextButton.icon(
                    onPressed: () => Navigator.push(
                      context,
                      MaterialPageRoute<void>(
                        builder: (_) => WikiPage(api: widget.api),
                      ),
                    ),
                    icon: const Icon(Icons.menu_book),
                    label: const Text('Explorar Wiki como visitante'),
                    style: TextButton.styleFrom(
                      foregroundColor: const Color(0xffe3eee5),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({
    super.key,
    required this.api,
    required this.user,
    required this.onSignOut,
    this.onThemeChanged,
  });
  final CowsmoApi api;
  final Map<String, dynamic> user;
  final Future<void> Function() onSignOut;
  final ValueChanged<String>? onThemeChanged;

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  Future<Map<String, dynamic>> observeHome(
    Future<Map<String, dynamic>> future,
  ) {
    future.then<void>(
      (_) {},
      onError: (Object error, StackTrace stack) {
        debugPrint('No se pudo actualizar el inicio: $error');
      },
    );
    return future;
  }

  late Future<Map<String, dynamic>> profile = observeHome(widget.api.profile());
  late Future<Map<String, dynamic>> progress = observeHome(
    widget.api.getData('/game/progress'),
  );
  late Future<Map<String, dynamic>> notifications = observeHome(
    widget.api.getData('/notifications?unread_only=true'),
  );
  late Future<Map<String, dynamic>> articles = observeHome(widget.api.wiki());
  late String section = widget.user['role'] == 'admin'
      ? 'Administración'
      : 'Inicio';
  StreamSubscription<Map<String, dynamic>>? events;

  @override
  void initState() {
    super.initState();
    events = widget.api.events.listen((event) {
      if (section != 'Inicio') return;
      final type = event['type'];
      final resource = event['resource'];
      if (type == 'reconnected' ||
          type == 'notification.created' ||
          (type == 'data.changed' &&
              {
                'profile',
                'progress',
                'notifications',
                'wiki',
              }.contains(resource))) {
        refreshHome();
      }
    });
  }

  @override
  void dispose() {
    events?.cancel();
    super.dispose();
  }

  void openSection(String value) => setState(() => section = value);

  void refreshHome() => setState(() {
    profile = observeHome(widget.api.profile());
    progress = observeHome(widget.api.getData('/game/progress'));
    notifications = observeHome(
      widget.api.getData('/notifications?unread_only=true'),
    );
    articles = observeHome(widget.api.wiki());
  });

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(section),
        actions: [
          IconButton(
            onPressed: widget.onSignOut,
            tooltip: 'Cerrar sesión',
            icon: const Icon(Icons.logout),
          ),
        ],
      ),
      drawer: Drawer(
        backgroundColor: const Color(0xff102b45),
        child: SafeArea(
          child: ListView(
            padding: const EdgeInsets.all(12),
            children: [
              Image.asset('assets/brand/cowsmo-logo-web.webp', height: 75),
              const Padding(
                padding: EdgeInsets.all(16),
                child: Text(
                  'MENÚ PRINCIPAL',
                  style: TextStyle(
                    color: Color(0xffb9c9d3),
                    fontWeight: FontWeight.bold,
                    letterSpacing: 1.2,
                  ),
                ),
              ),
              for (final item in menuForRole(widget.user['role'] == 'admin'))
                ListTile(
                  leading: item.asset == null
                      ? Icon(item.icon)
                      : Image.asset(
                          'assets/navigation/icon-${item.asset}-48.png',
                          width: 32,
                          height: 32,
                        ),
                  title: Text(item.label),
                  textColor: const Color(0xffd6e4e5),
                  iconColor: const Color(0xffd6e4e5),
                  selected: section == item.label,
                  selectedTileColor: const Color(0xfff5e9d0),
                  selectedColor: const Color(0xff102b45),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                  onTap: () {
                    Navigator.pop(context);
                    setState(() => section = item.label);
                  },
                ),
              const Divider(),
              ListTile(
                leading: const Icon(Icons.logout),
                title: const Text('Cerrar sesión'),
                textColor: const Color(0xffd6e4e5),
                iconColor: const Color(0xffd6e4e5),
                onTap: () {
                  Navigator.pop(context);
                  widget.onSignOut();
                },
              ),
            ],
          ),
        ),
      ),
      body: section != 'Inicio'
          ? section == 'Wiki-Cowsmo'
                ? WikiPage(api: widget.api, embedded: true)
                : MobileScreen(
                    key: ValueKey(section),
                    section: section,
                    api: widget.api,
                    userId: '${widget.user['id']}',
                    onThemeChanged: widget.onThemeChanged,
                  )
          : SafeArea(
              child: RefreshIndicator(
                onRefresh: () async {
                  refreshHome();
                  await Future.wait(
                    [profile, progress, notifications, articles].map(
                      (future) =>
                          future.then<void>((_) {}, onError: (Object _) {}),
                    ),
                  );
                },
                child: ListView(
                  physics: const AlwaysScrollableScrollPhysics(),
                  padding: const EdgeInsets.all(20),
                  children: [
                    Container(
                      padding: const EdgeInsets.all(24),
                      decoration: BoxDecoration(
                        gradient: const LinearGradient(
                          colors: [Color(0xff173b56), Color(0xff427b73)],
                        ),
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: FutureBuilder(
                        future: profile,
                        builder: (context, snapshot) {
                          if (snapshot.hasError) {
                            return Column(
                              children: [
                                Text(
                                  'No se pudo cargar tu perfil: ${snapshot.error}',
                                  style: const TextStyle(color: Colors.white),
                                ),
                                TextButton(
                                  onPressed: () => setState(
                                    () => profile = widget.api.profile(),
                                  ),
                                  style: TextButton.styleFrom(
                                    foregroundColor: Colors.white,
                                  ),
                                  child: const Text('Reintentar'),
                                ),
                              ],
                            );
                          }
                          final name =
                              snapshot.data?['display_name'] ?? 'explorador';
                          return Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              const Text(
                                'CENTRO DE MANDO',
                                style: TextStyle(
                                  color: Color(0xffd3dcae),
                                  fontSize: 11,
                                  letterSpacing: 1.5,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                              const SizedBox(height: 8),
                              Text(
                                '¡Hola, $name!',
                                style: Theme.of(context)
                                    .textTheme
                                    .headlineMedium
                                    ?.copyWith(
                                      color: Colors.white,
                                      fontWeight: FontWeight.bold,
                                    ),
                              ),
                              const Text(
                                'El universo necesita exploradores que cuiden cada rincón.',
                                style: TextStyle(color: Color(0xffd6e4e5)),
                              ),
                              const SizedBox(height: 12),
                              Wrap(
                                spacing: 8,
                                children: [
                                  FilledButton(
                                    style: FilledButton.styleFrom(
                                      backgroundColor: const Color(0xfff3e6c9),
                                      foregroundColor: const Color(0xff17364d),
                                    ),
                                    onPressed: () =>
                                        openSection('Progreso y rankings'),
                                    child: const Text('Ver mi progreso'),
                                  ),
                                  TextButton(
                                    onPressed: () => openSection('Wiki-Cowsmo'),
                                    style: TextButton.styleFrom(
                                      foregroundColor: Colors.white,
                                    ),
                                    child: const Text('Explorar Wiki'),
                                  ),
                                ],
                              ),
                              Align(
                                alignment: Alignment.centerRight,
                                child: Image.asset(
                                  'assets/brand/moo-ry-web.webp',
                                  height: 130,
                                ),
                              ),
                            ],
                          );
                        },
                      ),
                    ),
                    const SizedBox(height: 16),
                    LayoutBuilder(
                      builder: (context, constraints) {
                        final width = (constraints.maxWidth - 12) / 2;
                        return Wrap(
                          spacing: 12,
                          runSpacing: 4,
                          children: [
                            SizedBox(
                              width: width,
                              child: _HomeStat(
                                label: 'Niveles completados',
                                future: progress,
                                value: (data) =>
                                    data['completed_levels'] is List
                                    ? '${(data['completed_levels'] as List).length}'
                                    : '—',
                              ),
                            ),
                            SizedBox(
                              width: width,
                              child: _HomeStat(
                                label: 'Tiempo de juego',
                                future: progress,
                                value: (data) =>
                                    data['total_play_time_seconds'] is num
                                    ? '${(data['total_play_time_seconds'] as num) ~/ 60} min'
                                    : '—',
                              ),
                            ),
                            SizedBox(
                              width: width,
                              child: _HomeStat(
                                label: 'Avisos sin leer',
                                future: notifications,
                                value: (data) => '${data['total'] ?? '—'}',
                              ),
                            ),
                            SizedBox(
                              width: width,
                              child: Card(
                                child: ListTile(
                                  title: const Text('Tu cuenta'),
                                  subtitle: Text(
                                    widget.user['role'] == 'admin'
                                        ? 'Admin'
                                        : 'Jugador',
                                  ),
                                ),
                              ),
                            ),
                          ],
                        );
                      },
                    ),
                    const SizedBox(height: 20),
                    Text(
                      'Accesos rápidos',
                      style: Theme.of(context).textTheme.titleLarge,
                    ),
                    for (final item in const [
                      (
                        'Mi progreso',
                        'Consulta niveles y estadísticas',
                        Icons.emoji_events_outlined,
                        'Progreso y rankings',
                      ),
                      (
                        'Wiki-Cowsmo',
                        'Descubre el universo y sus personajes',
                        Icons.menu_book,
                        'Wiki-Cowsmo',
                      ),
                      (
                        'Favoritos',
                        'Tu colección personal',
                        Icons.favorite_border,
                        'Favoritos',
                      ),
                    ])
                      Card(
                        child: ListTile(
                          leading: Icon(item.$3),
                          title: Text(item.$1),
                          subtitle: Text(item.$2),
                          trailing: const Icon(Icons.chevron_right),
                          onTap: () => openSection(item.$4),
                        ),
                      ),
                    const SizedBox(height: 20),
                    Text(
                      'Artículos de la Wiki',
                      style: Theme.of(context).textTheme.titleLarge,
                    ),
                    FutureBuilder<Map<String, dynamic>>(
                      future: articles,
                      builder: (context, snapshot) {
                        if (snapshot.connectionState != ConnectionState.done) {
                          return const Center(
                            child: CircularProgressIndicator(),
                          );
                        }
                        if (snapshot.hasError) {
                          return Text(
                            'No se pudieron cargar los artículos: ${snapshot.error}',
                          );
                        }
                        final items = snapshot.data?['items'];
                        if (items is! List) {
                          return const Text(
                            'No se pudo leer el catálogo de la Wiki.',
                          );
                        }
                        if (items.isEmpty) {
                          return const Text(
                            'La Wiki está esperando contenido.',
                          );
                        }
                        return Column(
                          children: items
                              .whereType<Map<String, dynamic>>()
                              .take(3)
                              .map(
                                (article) => Card(
                                  child: ListTile(
                                    title: Text(
                                      '${article['title'] ?? 'Artículo'}',
                                    ),
                                    subtitle: Text(
                                      '${article['category'] ?? 'Universo'}',
                                    ),
                                    trailing: const Icon(Icons.chevron_right),
                                    onTap: () => openSection('Wiki-Cowsmo'),
                                  ),
                                ),
                              )
                              .toList(),
                        );
                      },
                    ),
                  ],
                ),
              ),
            ),
    );
  }
}

class _HomeStat extends StatelessWidget {
  const _HomeStat({
    required this.label,
    required this.future,
    required this.value,
  });
  final String label;
  final Future<Map<String, dynamic>> future;
  final String Function(Map<String, dynamic>) value;

  @override
  Widget build(BuildContext context) => Card(
    child: FutureBuilder<Map<String, dynamic>>(
      future: future,
      builder: (context, snapshot) => ListTile(
        title: Text(label),
        subtitle: Text(
          snapshot.hasError
              ? 'No disponible'
              : snapshot.hasData
              ? value(snapshot.data!)
              : '—',
        ),
      ),
    ),
  );
}

class WikiPage extends StatefulWidget {
  const WikiPage({super.key, required this.api, this.embedded = false});
  final CowsmoApi api;
  final bool embedded;

  @override
  State<WikiPage> createState() => _WikiPageState();
}

class _WikiPageState extends State<WikiPage> {
  static const categories = [
    'Mundos',
    'Personajes',
    'Insignias',
    'Niveles',
    'Mapas',
    'Historia',
  ];
  late Future<Map<String, dynamic>> articles = widget.api.wiki();
  String selected = 'Mundos';
  String search = '';
  StreamSubscription<Map<String, dynamic>>? events;

  @override
  void initState() {
    super.initState();
    events = widget.api.events.listen((event) {
      if (event['type'] == 'reconnected' ||
          (event['type'] == 'data.changed' && event['resource'] == 'wiki')) {
        setState(() => articles = widget.api.wiki());
      }
    });
  }

  @override
  void dispose() {
    events?.cancel();
    super.dispose();
  }

  String categoryOf(String value) {
    switch (value.trim().toLowerCase()) {
      case 'mundo':
      case 'mundos':
      case 'lugar':
      case 'lugares':
        return 'Mundos';
      case 'personaje':
      case 'personajes':
        return 'Personajes';
      case 'insignia':
      case 'insignias':
        return 'Insignias';
      case 'nivel':
      case 'niveles':
        return 'Niveles';
      case 'mapa':
      case 'mapas':
        return 'Mapas';
      default:
        return 'Historia';
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: widget.embedded ? null : AppBar(title: const Text('Wiki-Cowsmo')),
      body: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
              child: TextField(
                decoration: const InputDecoration(
                  labelText: 'Buscar artículo',
                  prefixIcon: Icon(Icons.search),
                ),
                onChanged: (value) =>
                    setState(() => search = value.toLowerCase().trim()),
              ),
            ),
            SizedBox(
              height: 64,
              child: ListView(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 12),
                children: categories
                    .map(
                      (category) => Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 4),
                        child: ChoiceChip(
                          label: Text(category),
                          selected: selected == category,
                          onSelected: (_) =>
                              setState(() => selected = category),
                        ),
                      ),
                    )
                    .toList(),
              ),
            ),
            Expanded(
              child: FutureBuilder(
                future: articles,
                builder: (context, snapshot) {
                  if (snapshot.connectionState != ConnectionState.done) {
                    return const Center(child: CircularProgressIndicator());
                  }
                  if (snapshot.hasError) {
                    return Center(
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Text(
                            'No se pudo cargar la Wiki: ${snapshot.error}',
                            textAlign: TextAlign.center,
                          ),
                          TextButton(
                            onPressed: () =>
                                setState(() => articles = widget.api.wiki()),
                            child: const Text('Reintentar'),
                          ),
                        ],
                      ),
                    );
                  }
                  final items = snapshot.data?['items'];
                  if (items is! List) {
                    return const Center(
                      child: Text('La respuesta de la Wiki no es válida.'),
                    );
                  }
                  final visible = items
                      .whereType<Map<String, dynamic>>()
                      .where(
                        (item) =>
                            categoryOf('${item['category'] ?? ''}') ==
                                selected &&
                            '${item['title']} ${item['content']}'
                                .toLowerCase()
                                .contains(search),
                      )
                      .toList();
                  final offline = snapshot.data?['_offline'] == true;
                  final cacheWarning = snapshot.data?['_cacheWarning'] == true;
                  return Column(
                    children: [
                      if (offline || cacheWarning)
                        Padding(
                          padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
                          child: Text(
                            offline
                                ? 'Sin conexión: estás viendo la última copia guardada de la Wiki.'
                                : 'No se pudo guardar la Wiki para consultarla sin conexión.',
                          ),
                        ),
                      Expanded(
                        child: visible.isEmpty
                            ? const Center(
                                child: Text('No hay artículos para mostrar.'),
                              )
                            : RefreshIndicator(
                                onRefresh: () async {
                                  final next = widget.api.wiki();
                                  setState(() => articles = next);
                                  await next;
                                },
                                child: ListView.builder(
                                  padding: const EdgeInsets.all(16),
                                  itemCount: visible.length,
                                  itemBuilder: (context, index) =>
                                      WikiCard(article: visible[index]),
                                ),
                              ),
                      ),
                    ],
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class WikiCard extends StatelessWidget {
  const WikiCard({super.key, required this.article});
  final Map<String, dynamic> article;

  Map<String, String> categoryFields(String category) {
    switch (category.trim().toLowerCase()) {
      case 'mundo':
      case 'mundos':
      case 'lugar':
      case 'lugares':
        return {
          'Características principales': 'characteristics',
          'Habitantes': 'inhabitants',
          'Condiciones ambientales': 'environmental_conditions',
          'Recursos naturales': 'natural_resources',
        };
      case 'personaje':
      case 'personajes':
        return {
          'Especie': 'species',
          'Rol en la historia': 'story_role',
          'Personalidad': 'personality',
          'Habilidades': 'abilities',
          'Equipamiento': 'equipment',
          'Antecedentes': 'background',
          'Relaciones': 'relationships',
        };
      case 'insignia':
      case 'insignias':
        return {
          'Requisito u objetivo': 'requirement',
          'Condiciones de desbloqueo': 'unlock_conditions',
          'Nivel relacionado': 'related_level',
          'Rareza': 'rarity',
          'Fecha de obtención': 'obtained_at',
        };
      case 'nivel':
      case 'niveles':
        return {
          'Número de nivel': 'number',
          'Objetivo principal': 'primary_objective',
          'Objetivos secundarios': 'secondary_objectives',
          'Personajes': 'characters',
          'Enemigos': 'enemies',
          'Mecánicas': 'mechanics',
          'Herramientas': 'tools',
          'Coleccionables': 'collectibles',
          'Recompensas': 'rewards',
          'Insignias': 'badges',
        };
      case 'mapa':
      case 'mapas':
        return {
          'Zonas principales': 'zones',
          'Niveles relacionados': 'related_levels',
          'Puntos de interés': 'points_of_interest',
          'Personajes': 'characters',
          'Recursos': 'resources',
          'Leyenda de símbolos': 'legend',
        };
      default:
        return {
          'Número de acto': 'act_number',
          'Historia completa': 'full_story',
          'Personajes involucrados': 'characters',
          'Acontecimientos clave': 'key_events',
          'Relación con otros capítulos': 'related_chapters',
        };
    }
  }

  @override
  Widget build(BuildContext context) {
    final rawDetails = article['details'];
    final details = rawDetails is Map<String, dynamic>
        ? rawDetails
        : <String, dynamic>{};
    final editorialNote = details['editorial_note'];
    final recordCode = details['record_code'];
    final validRecordCode =
        recordCode is String && RegExp(r'^WC-\d{3}$').hasMatch(recordCode)
        ? recordCode
        : null;
    final localImage = validRecordCode != null
        ? 'assets/wiki/$validRecordCode.webp'
        : article['slug'] == 'bienvenido-a-cowsmo-space-rescue'
        ? 'assets/wiki/extras/historia-cover.webp'
        : null;
    final recordNumber = validRecordCode == null
        ? null
        : int.tryParse(validRecordCode.substring(3));
    final imageAspectRatio = recordNumber == 1 || recordNumber == 2
        ? 3 / 2
        : recordNumber != null && recordNumber <= 22
        ? 1.0
        : 16 / 10;
    final image = details['image_url'];
    final Widget? imageWidget = localImage != null
        ? Image.asset(
            localImage,
            fit: BoxFit.contain,
            errorBuilder: (_, _, _) => const Text('Imagen no disponible'),
          )
        : image is String && image.isNotEmpty
        ? Image.network(
            image,
            fit: BoxFit.contain,
            errorBuilder: (_, _, _) => const Text('Imagen no disponible'),
          )
        : null;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (imageWidget != null)
              AspectRatio(
                aspectRatio: imageAspectRatio,
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(10),
                  child: ColoredBox(
                    color: Theme.of(context)
                        .colorScheme
                        .surfaceContainerHighest,
                    child: imageWidget,
                  ),
                ),
              ),
            Text(
              'ID: ${details['record_code'] ?? article['id'] ?? article['slug']} · ${article['category'] ?? 'Historia'}',
            ),
            const SizedBox(height: 8),
            Text(
              '${article['title'] ?? 'Sin título'}',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            Text('${details['subtitle'] ?? 'Subtítulo no publicado'}'),
            const SizedBox(height: 8),
            Text(
              '${details['description'] ?? article['content'] ?? 'Descripción no publicada'}',
            ),
            if (editorialNote is String && editorialNote.isNotEmpty)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 8),
                child: Text(
                  editorialNote,
                  style: Theme.of(context).textTheme.bodySmall
                      ?.copyWith(fontStyle: FontStyle.italic),
                ),
              ),
            ExpansionTile(
              title: const Text('Ver detalles completos'),
              tilePadding: EdgeInsets.zero,
              children: [
                for (final entry in {
                  'Tipo': details['type'],
                  'Ubicación': details['location'],
                  'Elementos relacionados': details['related_elements'],
                  'Estado': details['entry_status'],
                }.entries)
                  ListTile(
                    title: Text(entry.key),
                    subtitle: Text('${entry.value ?? 'No publicado'}'),
                  ),
                for (final entry in categoryFields(
                  '${article['category'] ?? ''}',
                ).entries)
                  ListTile(
                    title: Text(entry.key),
                    subtitle: Text('${details[entry.value] ?? 'No publicado'}'),
                  ),
                if (article['content'] is String)
                  ListTile(
                    title: const Text('Contenido'),
                    subtitle: Text(article['content'] as String),
                  ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
