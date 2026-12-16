import 'dart:async';

import 'package:flutter/material.dart';

import 'api.dart';
import 'admin_forms.dart';
import 'social_forms.dart';

class MenuItem {
  const MenuItem(this.label, this.icon, [this.asset]);
  final String label;
  final IconData icon;
  final String? asset;
}

List<MenuItem> menuForRole(bool admin) => [
  if (admin) ...[
    const MenuItem('Administración', Icons.shield),
    const MenuItem('Publicaciones Social', Icons.forum, 'social'),
    const MenuItem('Registro de convivencia', Icons.auto_awesome),
    const MenuItem('Reportes Social', Icons.flag),
  ] else ...[
    const MenuItem('Inicio', Icons.home, 'home'),
    const MenuItem('Social', Icons.forum, 'social'),
  ],
  const MenuItem('Mi perfil', Icons.person, 'profile'),
  if (!admin) ...[
    const MenuItem('Progreso y rankings', Icons.leaderboard, 'ranking'),
    const MenuItem('Logros', Icons.emoji_events, 'achievements'),
  ],
  const MenuItem('Wiki-Cowsmo', Icons.menu_book, 'wiki-cowsmo'),
  if (!admin) const MenuItem('Favoritos', Icons.favorite, 'favorites'),
  const MenuItem(
    'Actividad y notificaciones',
    Icons.notifications,
    'activity-notifications',
  ),
  const MenuItem('Configuración', Icons.settings, 'settings'),
];

class MobileScreen extends StatefulWidget {
  const MobileScreen({
    super.key,
    required this.section,
    required this.api,
    this.userId = '',
    this.onThemeChanged,
  });
  final String section;
  final CowsmoApi api;
  final String userId;
  final ValueChanged<String>? onThemeChanged;

  @override
  State<MobileScreen> createState() => _MobileScreenState();
}

class _MobileScreenState extends State<MobileScreen> {
  late Future<List<Map<String, dynamic>>> data = load();
  StreamSubscription<Map<String, dynamic>>? events;

  @override
  void initState() {
    super.initState();
    events = widget.api.events.listen((event) {
      if (widget.section == 'Configuración') return;
      final resources = switch (widget.section) {
        'Mi perfil' => {'profile'},
        'Progreso y rankings' => {'progress', 'rankings'},
        'Logros' => {'achievements'},
        'Social' => {'social'},
        'Favoritos' => {'favorites'},
        'Actividad y notificaciones' => {'activity', 'notifications'},
        'Administración' => {'admin.users', 'admin.scores'},
        'Publicaciones Social' => {'admin.social'},
        'Registro de convivencia' => {'admin.conduct'},
        'Reportes Social' => {'admin.reports'},
        _ => <String>{},
      };
      final type = event['type'];
      if (type == 'reconnected' ||
          (type == 'data.changed' && resources.contains(event['resource'])) ||
          (type == 'notification.created' &&
              resources.contains('notifications')) ||
          (type == 'activity.created' && resources.contains('activity')) ||
          (type == 'social.comments.changed' && resources.contains('social'))) {
        reload();
      }
    });
  }

  @override
  void dispose() {
    events?.cancel();
    super.dispose();
  }

  Future<List<Map<String, dynamic>>> load() async {
    final paths = switch (widget.section) {
      'Mi perfil' || 'Configuración' => ['/profiles/me'],
      'Progreso y rankings' => ['/game/progress', '/rankings/global'],
      'Logros' => ['/achievements'],
      'Social' => ['/social/posts'],
      'Favoritos' => ['/favorites'],
      'Actividad y notificaciones' => ['/activity-center'],
      'Administración' => ['/admin/users', '/admin/scores/pending'],
      'Publicaciones Social' => ['/admin/social/posts'],
      'Registro de convivencia' => ['/admin/social/conduct-log'],
      'Reportes Social' => ['/admin/social/reports'],
      _ => <String>[],
    };
    return Future.wait(
      paths.map((path) {
        if (path == '/activity-center') {
          return widget.api.activityCenter(widget.userId);
        }
        return widget.api.getData(path, listResponse: path == '/admin/users');
      }),
    );
  }

  void reload() => setState(() => data = load());

  Future<void> editPost({
    Map<String, dynamic>? post,
    required bool admin,
  }) async {
    final message = await Navigator.push<String>(
      context,
      MaterialPageRoute(
        builder: (_) => PostEditor(api: widget.api, admin: admin, post: post),
      ),
    );
    if (message != null && mounted) {
      reload();
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(message)));
    }
  }

  Future<void> createAdminItem(bool article) async {
    final created = await Navigator.push<bool>(
      context,
      MaterialPageRoute(
        builder: (_) => AdminCreationPage(api: widget.api, article: article),
      ),
    );
    if (created == true && mounted) {
      reload();
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(article ? 'Artículo creado.' : 'Temporada creada.'),
        ),
      );
    }
  }

  Future<bool> confirm(String message) async =>
      await showDialog<bool>(
        context: context,
        builder: (context) => AlertDialog(
          content: Text(message),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: const Text('Cancelar'),
            ),
            FilledButton(
              onPressed: () => Navigator.pop(context, true),
              child: const Text('Confirmar'),
            ),
          ],
        ),
      ) ??
      false;

  Future<void> report(Map<String, dynamic> post) async {
    final controller = TextEditingController();
    final reason = await showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Reportar publicación'),
        content: TextField(
          controller: controller,
          maxLength: 500,
          maxLines: 3,
          decoration: const InputDecoration(labelText: 'Motivo'),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Cancelar'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, controller.text.trim()),
            child: const Text('Enviar'),
          ),
        ],
      ),
    );
    controller.dispose();
    if (!mounted || reason == null) return;
    if (reason.length < 3) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('El motivo debe tener al menos 3 caracteres.'),
        ),
      );
      return;
    }
    await mutate(
      'POST',
      '/social/posts/${Uri.encodeComponent('${post['id']}')}/report',
      body: {'target': 'post', 'reason': reason},
    );
  }

  Future<void> announcement() async {
    final title = TextEditingController(), message = TextEditingController();
    final values = await showDialog<List<String>>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Anuncio del sistema'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: title,
              maxLength: 120,
              decoration: const InputDecoration(labelText: 'Título'),
            ),
            TextField(
              controller: message,
              maxLength: 1000,
              maxLines: 3,
              decoration: const InputDecoration(labelText: 'Mensaje'),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Cancelar'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, [
              title.text.trim(),
              message.text.trim(),
            ]),
            child: const Text('Continuar'),
          ),
        ],
      ),
    );
    title.dispose();
    message.dispose();
    if (!mounted || values == null) return;
    if (values[0].length < 3 || values[1].isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text(
            'Escribe un título de al menos 3 caracteres y un mensaje.',
          ),
        ),
      );
      return;
    }
    if (await confirm('¿Enviar este anuncio a todos los usuarios activos?') &&
        mounted) {
      final sent = await mutate(
        'POST',
        '/admin/notifications',
        body: {'title': values[0], 'message': values[1]},
      );
      if (mounted && sent) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('Anuncio enviado.')));
      }
    }
  }

  Future<bool> mutate(
    String method,
    String path, {
    Map<String, dynamic>? body,
  }) async {
    try {
      await widget.api.sendData(method, path, body: body);
      if (mounted) reload();
      return true;
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('No se pudo completar la acción: $error')),
        );
      }
      return false;
    }
  }

  List<Map<String, dynamic>> items(Map<String, dynamic> response) {
    final value = response['items'];
    if (value is! List) {
      throw const FormatException('Respuesta de lista no válida.');
    }
    return value.whereType<Map<String, dynamic>>().toList();
  }

  Widget heading(String title, [String? description]) => Padding(
    padding: const EdgeInsets.fromLTRB(4, 8, 4, 16),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(title, style: Theme.of(context).textTheme.headlineSmall),
        if (description != null) Text(description),
      ],
    ),
  );

  Widget listCards(
    List<Map<String, dynamic>> records,
    Widget Function(Map<String, dynamic>) builder,
  ) {
    if (records.isEmpty) {
      return const Card(
        child: ListTile(title: Text('No hay elementos para mostrar.')),
      );
    }
    return Column(children: records.map(builder).toList());
  }

  Widget details(
    String title,
    String subtitle, {
    Widget? trailing,
    VoidCallback? onTap,
  }) => Card(
    child: ListTile(
      title: Text(title),
      subtitle: Text(subtitle),
      trailing: trailing,
      onTap: onTap,
    ),
  );

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: FutureBuilder<List<Map<String, dynamic>>>(
        future: data,
        builder: (context, snapshot) {
          if (snapshot.connectionState != ConnectionState.done) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(
              child: Padding(
                padding: const EdgeInsets.all(20),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      'No se pudo cargar ${widget.section}: ${snapshot.error}',
                      textAlign: TextAlign.center,
                    ),
                    TextButton(
                      onPressed: reload,
                      child: const Text('Reintentar'),
                    ),
                  ],
                ),
              ),
            );
          }
          final responses = snapshot.data!;
          return RefreshIndicator(
            onRefresh: () async {
              final next = load();
              setState(() => data = next);
              await next;
            },
            child: ListView(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.all(16),
              children: buildContent(responses),
            ),
          );
        },
      ),
    );
  }

  List<Widget> buildContent(List<Map<String, dynamic>> responses) {
    final data = responses.first;
    switch (widget.section) {
      case 'Mi perfil':
        return [
          heading('Mi perfil', 'Tu identidad en Cowsmo'),
          details(
            '${data['display_name'] ?? 'Explorador'}',
            '@${data['username'] ?? ''}\n${data['biography'] ?? ''}',
          ),
          details('Puntos de confianza', '${data['society_points'] ?? 0}'),
          FilledButton.icon(
            onPressed: () async {
              final saved = await Navigator.push<bool>(
                context,
                MaterialPageRoute(
                  builder: (_) => ProfileEditor(api: widget.api, profile: data),
                ),
              );
              if (saved == true && mounted) reload();
            },
            icon: const Icon(Icons.edit),
            label: const Text('Editar perfil'),
          ),
        ];
      case 'Configuración':
        return [
          heading('Configuración', 'Preferencias de tu cuenta'),
          SettingsEditor(
            api: widget.api,
            profile: data,
            onThemeChanged: widget.onThemeChanged,
          ),
        ];
      case 'Progreso y rankings':
        final completed = data['completed_levels'];
        return [
          heading(
            'Mi progreso',
            'La información se sincroniza desde el videojuego.',
          ),
          details(
            'Niveles completados',
            '${completed is List ? completed.length : 0}',
          ),
          details(
            'Mundo actual',
            '${data['current_world_id'] ?? 'No definido'}',
          ),
          details(
            'Nivel actual',
            '${data['current_level_id'] ?? 'No definido'}',
          ),
          details(
            'Tiempo de juego',
            '${((data['total_play_time_seconds'] as num?) ?? 0) ~/ 60} minutos',
          ),
          heading('Ranking global'),
          listCards(
            items(responses[1]),
            (entry) => details(
              '${entry['position']}. ${entry['display_name'] ?? entry['username'] ?? 'Explorador'}',
              '${entry['total_score'] ?? 0} puntos · ${entry['levels_count'] ?? 0} niveles',
            ),
          ),
        ];
      case 'Logros':
        return [
          heading('Mis logros'),
          listCards(
            items(data),
            (entry) => details(
              '${entry['name'] ?? entry['title'] ?? entry['badge_id'] ?? entry['achievement_id'] ?? 'Logro'}',
              '${entry['description'] ?? 'Reconocimiento desbloqueado'}',
            ),
          ),
        ];
      case 'Social':
        return [
          heading('Social', 'Comunidad Cowsmo'),
          FilledButton.icon(
            onPressed: () => editPost(admin: false),
            icon: const Icon(Icons.add),
            label: const Text('Crear publicación'),
          ),
          listCards(items(data), (post) {
            final id = Uri.encodeComponent('${post['id']}');
            final liked = post['liked_by_user'] == true;
            return Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '${post['author'] ?? 'Comunidad Cowsmo'}',
                      style: Theme.of(context).textTheme.titleMedium,
                    ),
                    Align(
                      alignment: Alignment.centerRight,
                      child: PopupMenuButton<String>(
                        tooltip: 'Opciones de publicación',
                        onSelected: (action) async {
                          if (action == 'edit') {
                            await editPost(admin: false, post: post);
                          } else if (action == 'report') {
                            await report(post);
                          } else if (action == 'favorite') {
                            await mutate(
                              'POST',
                              '/favorites',
                              body: {
                                'target_type': 'post',
                                'target_id': '${post['id']}',
                              },
                            );
                          } else if (action == 'hide' &&
                              await confirm('¿Ocultar esta publicación?') &&
                              mounted) {
                            await mutate(
                              'POST',
                              '/social/posts/$id/hide',
                              body: {'scope': 'post'},
                            );
                          }
                        },
                        itemBuilder: (_) => [
                          if (post['author_id'] == widget.userId)
                            const PopupMenuItem(
                              value: 'edit',
                              child: Text('Editar'),
                            ),
                          const PopupMenuItem(
                            value: 'favorite',
                            child: Text('Agregar a favoritos'),
                          ),
                          const PopupMenuItem(
                            value: 'hide',
                            child: Text('Ocultar'),
                          ),
                          if (post['author_id'] != widget.userId)
                            const PopupMenuItem(
                              value: 'report',
                              child: Text('Reportar'),
                            ),
                        ],
                      ),
                    ),
                    Text('${post['region'] ?? ''} · ${post['country'] ?? ''}'),
                    const SizedBox(height: 8),
                    Text('${post['content'] ?? ''}'),
                    if (post['media_url'] is String &&
                        (post['media_url'] as String).isNotEmpty) ...[
                      const SizedBox(height: 12),
                      SocialPostImage(url: post['media_url'] as String),
                    ],
                    Wrap(
                      children: [
                        TextButton.icon(
                          onPressed: () => mutate(
                            liked ? 'DELETE' : 'POST',
                            '/social/posts/$id/like',
                          ),
                          icon: Icon(
                            liked ? Icons.favorite : Icons.favorite_border,
                          ),
                          label: Text('${post['likes_count'] ?? 0}'),
                        ),
                        TextButton.icon(
                          onPressed: () => Navigator.push(
                            context,
                            MaterialPageRoute<void>(
                              builder: (_) => CommentsPage(
                                api: widget.api,
                                id: '${post['id']}',
                              ),
                            ),
                          ),
                          icon: const Icon(Icons.comment_outlined),
                          label: Text('${post['comments_count'] ?? 0}'),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            );
          }),
        ];
      case 'Favoritos':
        return [
          heading('Favoritos'),
          listCards(
            items(data),
            (entry) => details(
              '${entry['target_type'] ?? 'Elemento'}',
              'ID: ${entry['target_id'] ?? ''}',
              trailing: IconButton(
                tooltip: 'Eliminar favorito',
                icon: const Icon(Icons.delete_outline),
                onPressed: () => mutate(
                  'DELETE',
                  '/favorites/${Uri.encodeComponent('${entry['id']}')}',
                ),
              ),
            ),
          ),
        ];
      case 'Actividad y notificaciones':
        final queue =
            (data['_queuedNotifications'] as List?)
                ?.whereType<Map<String, dynamic>>()
                .toList() ??
            <Map<String, dynamic>>[];
        final pendingCount = queue
            .where((entry) => entry['state'] == 'pending')
            .length;
        final syncError = data['_syncError'];
        return [
          heading(
            'Actividad y notificaciones',
            data['_offline'] == true
                ? 'Sin conexión: estás viendo la última copia guardada.'
                : null,
          ),
          if (syncError is String)
            Card(
              color: Theme.of(context).colorScheme.errorContainer,
              child: ListTile(
                leading: const Icon(Icons.sync_problem),
                title: const Text('No se pudo sincronizar'),
                subtitle: Text(syncError),
              ),
            ),
          if (queue.isNotEmpty)
            Card(
              child: Column(
                children: [
                  ListTile(
                    leading: const Icon(Icons.sync),
                    title: Text(
                      pendingCount > 0
                          ? '$pendingCount notificación(es) pendiente(s)'
                          : '${queue.length} notificación(es) por revisar',
                    ),
                    subtitle: const Text(
                      'Los cambios pendientes se conservan en este dispositivo y en esta cuenta.',
                    ),
                    trailing: pendingCount == 0
                        ? null
                        : IconButton(
                            tooltip: 'Sincronizar notificaciones',
                            icon: const Icon(Icons.refresh),
                            onPressed: () async {
                              final error = await widget.api
                                  .syncNotificationReads(widget.userId);
                              if (!mounted) return;
                              reload();
                              ScaffoldMessenger.of(context).showSnackBar(
                                SnackBar(
                                  content: Text(
                                    error == null
                                        ? 'Sincronización completada.'
                                        : 'No se pudo sincronizar: $error',
                                  ),
                                ),
                              );
                            },
                          ),
                  ),
                  for (final item in queue.where(
                    (entry) => entry['state'] == 'review',
                  ))
                    ListTile(
                      leading: const Icon(Icons.error_outline),
                      title: Text('Requiere revisión: ${item['id']}'),
                      subtitle: Text(
                        '${item['error'] ?? 'No se pudo confirmar.'}',
                      ),
                      trailing: TextButton(
                        onPressed: () async {
                          if (!await confirm(
                                '¿Descartar esta acción pendiente? Ya no se intentará sincronizar.',
                              ) ||
                              !mounted) {
                            return;
                          }
                          try {
                            await widget.api.discardNotificationRead(
                              widget.userId,
                              '${item['id']}',
                            );
                            if (mounted) reload();
                          } catch (error) {
                            if (mounted) {
                              ScaffoldMessenger.of(context).showSnackBar(
                                SnackBar(
                                  content: Text('No se pudo descartar: $error'),
                                ),
                              );
                            }
                          }
                        },
                        child: const Text('Descartar'),
                      ),
                    ),
                ],
              ),
            ),
          listCards(items(data), (entry) {
            final queued = queue.cast<Map<String, dynamic>?>().firstWhere(
              (item) => item?['id'] == '${entry['id']}',
              orElse: () => null,
            );
            final state = queued?['state'];
            final notification = entry['kind'] == 'notification';
            return details(
              '${entry['title'] ?? 'Actividad'}',
              [
                '${entry['description'] ?? ''}',
                if (state == 'pending') 'Pendiente de sincronizar',
                if (state == 'review')
                  'Requiere revisión: ${queued?['error'] ?? 'No se pudo confirmar.'}',
              ].where((text) => text.isNotEmpty).join('\n'),
              trailing: notification && entry['read'] == false && queued == null
                  ? IconButton(
                      tooltip: 'Marcar como leída',
                      icon: const Icon(Icons.mark_email_read_outlined),
                      onPressed: () async {
                        try {
                          final error = await widget.api.markNotificationRead(
                            widget.userId,
                            '${entry['id']}',
                          );
                          if (!mounted) return;
                          reload();
                          ScaffoldMessenger.of(context).showSnackBar(
                            SnackBar(
                              content: Text(
                                error == null
                                    ? 'Notificación marcada como leída.'
                                    : 'Se guardó la acción pendiente. No se pudo sincronizar: $error',
                              ),
                            ),
                          );
                        } catch (error) {
                          if (mounted) {
                            ScaffoldMessenger.of(context).showSnackBar(
                              SnackBar(
                                content: Text(
                                  'No se pudo guardar la acción: $error',
                                ),
                              ),
                            );
                          }
                        }
                      },
                    )
                  : state == 'pending'
                  ? const Icon(Icons.schedule)
                  : state == 'review'
                  ? const Icon(Icons.error_outline)
                  : null,
            );
          }),
        ];
      case 'Administración':
        return [
          heading(
            'Administración',
            'Gestión de cuentas y puntuaciones pendientes.',
          ),
          FilledButton.icon(
            onPressed: announcement,
            icon: const Icon(Icons.campaign),
            label: const Text('Enviar anuncio'),
          ),
          Wrap(
            spacing: 8,
            children: [
              OutlinedButton.icon(
                onPressed: () => createAdminItem(true),
                icon: const Icon(Icons.article),
                label: const Text('Crear artículo Wiki'),
              ),
              OutlinedButton.icon(
                onPressed: () => createAdminItem(false),
                icon: const Icon(Icons.emoji_events),
                label: const Text('Crear temporada'),
              ),
            ],
          ),
          heading('Usuarios'),
          listCards(
            items(data),
            (entry) => details(
              '${entry['email']}',
              '${entry['role']} · ${entry['status']}',
              trailing: PopupMenuButton<String>(
                tooltip: 'Gestionar usuario',
                onSelected: (action) async {
                  final parts = action.split(':');
                  if (await confirm(
                        '¿Cambiar ${parts[0] == 'role' ? 'el rol' : 'el estado'} de ${entry['email']} a ${parts[1]}?',
                      ) &&
                      mounted) {
                    await mutate(
                      'PATCH',
                      '/admin/users/${Uri.encodeComponent('${entry['id']}')}/${parts[0]}',
                      body: {parts[0]: parts[1]},
                    );
                  }
                },
                itemBuilder: (_) => const [
                  PopupMenuItem(
                    value: 'role:user',
                    child: Text('Rol: jugador'),
                  ),
                  PopupMenuItem(
                    value: 'role:admin',
                    child: Text('Rol: administrador'),
                  ),
                  PopupMenuItem(
                    value: 'status:active',
                    child: Text('Estado: activo'),
                  ),
                  PopupMenuItem(
                    value: 'status:locked',
                    child: Text('Estado: bloqueado'),
                  ),
                  PopupMenuItem(
                    value: 'status:disabled',
                    child: Text('Estado: desactivado'),
                  ),
                ],
              ),
            ),
          ),
          heading('Puntuaciones pendientes'),
          listCards(
            items(responses[1]),
            (entry) => details(
              '${entry['level_id'] ?? 'Nivel'}',
              '${entry['score'] ?? 0} puntos',
              trailing: IconButton(
                tooltip: 'Validar puntuación',
                icon: const Icon(Icons.check_circle_outline),
                onPressed: () async {
                  final confirmed = await showDialog<bool>(
                    context: context,
                    builder: (context) => AlertDialog(
                      title: const Text('Validar puntuación'),
                      content: Text(
                        '¿Validar ${entry['score']} puntos para ${entry['display_name'] ?? entry['username'] ?? 'este jugador'}?',
                      ),
                      actions: [
                        TextButton(
                          onPressed: () => Navigator.pop(context, false),
                          child: const Text('Cancelar'),
                        ),
                        FilledButton(
                          onPressed: () => Navigator.pop(context, true),
                          child: const Text('Validar'),
                        ),
                      ],
                    ),
                  );
                  if (confirmed == true && mounted) {
                    await mutate(
                      'PATCH',
                      '/admin/scores/${Uri.encodeComponent('${entry['id']}')}/validate',
                    );
                  }
                },
              ),
            ),
          ),
        ];
      case 'Publicaciones Social':
        return [
          heading('Publicaciones Social', 'Gestión administrativa'),
          FilledButton.icon(
            onPressed: () => editPost(admin: true),
            icon: const Icon(Icons.add),
            label: const Text('Crear publicación'),
          ),
          listCards(
            items(data),
            (entry) => details(
              '${entry['author'] ?? 'Comunidad'}',
              '${entry['content'] ?? ''}\nEstado: ${entry['status'] ?? ''}',
              trailing: PopupMenuButton<String>(
                onSelected: (action) async {
                  final id = Uri.encodeComponent('${entry['id']}');
                  if (action == 'edit') {
                    await editPost(admin: true, post: entry);
                  } else if (action == 'delete') {
                    if (await confirm('¿Eliminar esta publicación?') &&
                        mounted) {
                      await mutate('DELETE', '/admin/social/posts/$id');
                    }
                  } else {
                    await mutate(
                      'PATCH',
                      '/admin/social/posts/$id',
                      body: {'status': action},
                    );
                  }
                },
                itemBuilder: (_) => const [
                  PopupMenuItem(value: 'edit', child: Text('Editar')),
                  PopupMenuItem(value: 'published', child: Text('Publicar')),
                  PopupMenuItem(value: 'hidden', child: Text('Ocultar')),
                  PopupMenuItem(value: 'delete', child: Text('Eliminar')),
                ],
              ),
            ),
          ),
        ];
      case 'Registro de convivencia':
        return [
          heading('Registro de convivencia'),
          listCards(
            items(data),
            (entry) => details(
              '${entry['display_name'] ?? 'Usuario'}',
              '${entry['reason'] ?? ''} · ${entry['change'] ?? 0} puntos',
            ),
          ),
        ];
      case 'Reportes Social':
        return [
          heading('Reportes Social', 'Revisión de reportes'),
          listCards(
            items(data),
            (entry) => details(
              '${entry['target_type'] ?? 'Reporte'}',
              '${entry['reason'] ?? ''}\nEstado: ${entry['status'] ?? ''}',
              trailing: entry['can_resolve'] == true
                  ? IconButton(
                      tooltip: 'Resolver reporte',
                      icon: const Icon(Icons.fact_check_outlined),
                      onPressed: () async {
                        final saved = await Navigator.push<bool>(
                          context,
                          MaterialPageRoute(
                            builder: (_) => ReportResolutionPage(
                              api: widget.api,
                              report: entry,
                            ),
                          ),
                        );
                        if (saved == true && mounted) reload();
                      },
                    )
                  : null,
            ),
          ),
        ];
      default:
        return [heading(widget.section)];
    }
  }
}

class SocialPostImage extends StatelessWidget {
  const SocialPostImage({super.key, required this.url});
  final String url;

  @override
  Widget build(BuildContext context) {
    Widget image;
    Widget unavailable(BuildContext context, Object error, StackTrace? stack) =>
        const Center(child: Text('Imagen no disponible'));
    if (url.startsWith('/assets/social/')) {
      image = Image.asset(
        url.substring(1),
        fit: BoxFit.contain,
        errorBuilder: unavailable,
      );
    } else if (url.startsWith('data:image/')) {
      try {
        image = Image.memory(
          UriData.parse(url).contentAsBytes(),
          fit: BoxFit.contain,
          errorBuilder: unavailable,
        );
      } on FormatException {
        image = const Center(child: Text('Imagen no disponible'));
      }
    } else {
      final uri = Uri.tryParse(url);
      image =
          uri != null &&
              uri.hasAuthority &&
              (uri.scheme == 'http' || uri.scheme == 'https')
          ? Image.network(url, fit: BoxFit.contain, errorBuilder: unavailable)
          : const Center(child: Text('Imagen no disponible'));
    }
    return ClipRRect(
      borderRadius: BorderRadius.circular(12),
      child: AspectRatio(
        aspectRatio: 1,
        child: ColoredBox(
          color: Theme.of(context).colorScheme.surfaceContainerHighest,
          child: image,
        ),
      ),
    );
  }
}

class ProfileEditor extends StatefulWidget {
  const ProfileEditor({super.key, required this.api, required this.profile});
  final CowsmoApi api;
  final Map<String, dynamic> profile;
  @override
  State<ProfileEditor> createState() => _ProfileEditorState();
}

class _ProfileEditorState extends State<ProfileEditor> {
  late final name = TextEditingController(
    text: '${widget.profile['display_name'] ?? ''}',
  );
  late final bio = TextEditingController(
    text: '${widget.profile['biography'] ?? ''}',
  );
  bool busy = false;
  String? error;

  @override
  void dispose() {
    name.dispose();
    bio.dispose();
    super.dispose();
  }

  Future<void> save() async {
    if (name.text.trim().isEmpty) {
      setState(() => error = 'Escribe tu nombre.');
      return;
    }
    setState(() {
      busy = true;
      error = null;
    });
    try {
      await widget.api.sendData(
        'PATCH',
        '/profiles/me',
        body: {'display_name': name.text.trim(), 'biography': bio.text},
      );
      if (mounted) Navigator.pop(context, true);
    } catch (e) {
      if (mounted) setState(() => error = '$e');
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Editar perfil')),
    body: ListView(
      padding: const EdgeInsets.all(20),
      children: [
        TextField(
          controller: name,
          maxLength: 60,
          decoration: const InputDecoration(labelText: 'Nombre visible'),
        ),
        const SizedBox(height: 12),
        TextField(
          controller: bio,
          maxLength: 500,
          maxLines: 4,
          decoration: const InputDecoration(labelText: 'Biografía'),
        ),
        if (error != null)
          Text(
            error!,
            style: TextStyle(color: Theme.of(context).colorScheme.error),
          ),
        FilledButton(
          onPressed: busy ? null : save,
          child: const Text('Guardar'),
        ),
      ],
    ),
  );
}

class SettingsEditor extends StatefulWidget {
  const SettingsEditor({
    super.key,
    required this.api,
    required this.profile,
    this.onThemeChanged,
  });
  final CowsmoApi api;
  final Map<String, dynamic> profile;
  final ValueChanged<String>? onThemeChanged;
  @override
  State<SettingsEditor> createState() => _SettingsEditorState();
}

class _SettingsEditorState extends State<SettingsEditor> {
  late final Map preferences = widget.profile['preferences'] is Map
      ? widget.profile['preferences'] as Map
      : {};
  late String theme = preferences['theme'] ?? 'system';
  late bool notifications = preferences['notifications_enabled'] ?? true;
  bool busy = false;
  String? message;

  Future<void> save() async {
    setState(() {
      busy = true;
      message = null;
    });
    try {
      await widget.api.sendData(
        'PATCH',
        '/profiles/me',
        body: {'theme': theme, 'notifications_enabled': notifications},
      );
      if (mounted) {
        widget.onThemeChanged?.call(theme);
        setState(() => message = 'Preferencias guardadas.');
      }
    } catch (error) {
      if (mounted) setState(() => message = 'No se pudo guardar: $error');
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Card(
    child: Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          DropdownButtonFormField<String>(
            initialValue: theme,
            decoration: const InputDecoration(labelText: 'Tema de la cuenta'),
            items: const [
              DropdownMenuItem(value: 'system', child: Text('Sistema')),
              DropdownMenuItem(value: 'light', child: Text('Claro')),
              DropdownMenuItem(value: 'dark', child: Text('Oscuro')),
            ],
            onChanged: busy
                ? null
                : (value) => setState(() => theme = value ?? theme),
          ),
          SwitchListTile(
            title: const Text('Notificaciones'),
            value: notifications,
            onChanged: busy
                ? null
                : (value) => setState(() => notifications = value),
          ),
          if (message != null) Text(message!),
          FilledButton(
            onPressed: busy ? null : save,
            child: const Text('Guardar preferencias'),
          ),
        ],
      ),
    ),
  );
}

class CommentsPage extends StatefulWidget {
  const CommentsPage({super.key, required this.api, required this.id});
  final CowsmoApi api;
  final String id;
  @override
  State<CommentsPage> createState() => _CommentsPageState();
}

class _CommentsPageState extends State<CommentsPage> {
  final input = TextEditingController();
  late Future<Map<String, dynamic>> comments = fetch();
  bool busy = false;
  String? replyTo;
  String? replyAuthor;
  StreamSubscription<Map<String, dynamic>>? events;
  @override
  void initState() {
    super.initState();
    events = widget.api.events.listen((event) {
      if (event['type'] == 'reconnected' ||
          (event['type'] == 'social.comments.changed' &&
              event['post_id'] == widget.id)) {
        setState(() => comments = fetch());
      }
    });
  }

  Future<Map<String, dynamic>> fetch() => widget.api.getData(
    '/social/posts/${Uri.encodeComponent(widget.id)}/comments',
  );
  @override
  void dispose() {
    events?.cancel();
    input.dispose();
    super.dispose();
  }

  Future<void> send() async {
    if (input.text.trim().isEmpty) return;
    setState(() => busy = true);
    try {
      final result = await widget.api.sendData(
        'POST',
        '/social/posts/${Uri.encodeComponent(widget.id)}/comments',
        body: {
          'text': input.text.trim(),
          if (replyTo != null) 'parent_comment_id': replyTo,
        },
      );
      if (mounted) {
        input.clear();
        setState(() {
          comments = fetch();
          replyTo = null;
          replyAuthor = null;
        });
        final message = result['moderation_message'];
        if (message is String && result['moderation_censored'] == true) {
          ScaffoldMessenger.of(context)
              .showSnackBar(SnackBar(content: Text(message)));
        }
      }
    } catch (error) {
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text('No se pudo comentar: $error')));
      }
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Comentarios')),
    body: SafeArea(
      child: Column(
        children: [
          Expanded(
            child: FutureBuilder(
              future: comments,
              builder: (context, snapshot) {
                if (snapshot.connectionState != ConnectionState.done) {
                  return const Center(child: CircularProgressIndicator());
                }
                if (snapshot.hasError) {
                  return Center(
                    child: Text(
                      'No se pudieron cargar los comentarios: ${snapshot.error}',
                    ),
                  );
                }
                final entries = snapshot.data?['items'];
                if (entries is! List) {
                  return const Center(child: Text('Respuesta no válida.'));
                }
                if (entries.isEmpty) {
                  return const Center(
                    child: Text('Todavía no hay comentarios.'),
                  );
                }
                return ListView(
                  children: entries
                      .whereType<Map<String, dynamic>>()
                      .map(
                        (entry) => ListTile(
                          contentPadding: EdgeInsets.only(
                            left: entry['parent_comment_id'] == null ? 16 : 40,
                            right: 16,
                          ),
                          title: Text('${entry['author'] ?? 'Explorador'}'),
                          subtitle: Text('${entry['text'] ?? ''}'),
                          trailing: IconButton(
                            tooltip: 'Responder',
                            icon: const Icon(Icons.reply),
                            onPressed: busy
                                ? null
                                : () => setState(() {
                                    replyTo = '${entry['id']}';
                                    replyAuthor =
                                        '${entry['author'] ?? 'Explorador'}';
                                  }),
                          ),
                        ),
                      )
                      .toList(),
                );
              },
            ),
          ),
          if (replyTo != null)
            ListTile(
              title: Text('Respondiendo a $replyAuthor'),
              trailing: IconButton(
                tooltip: 'Cancelar respuesta',
                icon: const Icon(Icons.close),
                onPressed: busy
                    ? null
                    : () => setState(() {
                        replyTo = null;
                        replyAuthor = null;
                      }),
              ),
            ),
          Padding(
            padding: const EdgeInsets.all(12),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: input,
                    enabled: !busy,
                    maxLength: 400,
                    decoration: const InputDecoration(
                      labelText: 'Escribe un comentario',
                    ),
                  ),
                ),
                IconButton(
                  onPressed: busy ? null : send,
                  icon: const Icon(Icons.send),
                  tooltip: 'Enviar',
                ),
              ],
            ),
          ),
        ],
      ),
    ),
  );
}
