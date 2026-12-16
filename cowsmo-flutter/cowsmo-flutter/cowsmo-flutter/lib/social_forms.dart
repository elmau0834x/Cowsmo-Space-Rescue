import 'package:flutter/material.dart';

import 'api.dart';

class PostEditor extends StatefulWidget {
  const PostEditor({
    super.key,
    required this.api,
    required this.admin,
    this.post,
  });
  final CowsmoApi api;
  final bool admin;
  final Map<String, dynamic>? post;
  @override
  State<PostEditor> createState() => _PostEditorState();
}

class _PostEditorState extends State<PostEditor> {
  final form = GlobalKey<FormState>();
  late final content = TextEditingController(
    text: widget.post?['content'] as String? ?? '',
  );
  late final category = TextEditingController(
    text: widget.post?['category'] as String? ?? '',
  );
  late final media = TextEditingController(
    text: existingImageIsEmbedded
        ? ''
        : widget.post?['media_url'] as String? ?? '',
  );
  bool get existingImageIsEmbedded =>
      (widget.post?['media_url'] as String?)?.startsWith('data:image/') ??
      false;
  late String zone = widget.post?['zone'] as String? ?? 'green';
  late String privacy = widget.post?['privacy'] as String? ?? 'public';
  late String language = widget.post?['language'] as String? ?? 'Español';
  late String status = widget.post?['status'] as String? ?? 'draft';
  String? country;
  String? region;
  bool busy = false;
  String? error;
  late Future<Map<String, dynamic>> locations = widget.api.getData(
    '/social/locations',
  );

  @override
  void initState() {
    super.initState();
    country = widget.post?['country'] as String?;
    region = widget.post?['region'] as String?;
  }

  @override
  void dispose() {
    content.dispose();
    category.dispose();
    media.dispose();
    super.dispose();
  }

  Future<void> save() async {
    if (!form.currentState!.validate()) return;
    if (country == null || region == null) {
      setState(() => error = 'Selecciona país y región.');
      return;
    }
    setState(() {
      busy = true;
      error = null;
    });
    final id = widget.post?['id'];
    final path = widget.admin ? '/admin/social/posts' : '/social/posts';
    try {
      final result = await widget.api.sendData(
        id == null ? 'POST' : 'PATCH',
        id == null ? path : '$path/${Uri.encodeComponent('$id')}',
        body: {
          'zone': zone,
          'privacy': privacy,
          'country': country,
          'region': region,
          'language': language,
          'category': category.text.trim(),
          'content': content.text.trim(),
          if (!existingImageIsEmbedded || media.text.trim().isNotEmpty)
            'media_url': media.text.trim().isEmpty ? null : media.text.trim(),
          if (widget.admin) 'status': status,
        },
      );
      if (mounted) {
        Navigator.pop(
          context,
          result['moderation_message'] as String? ?? 'Publicación guardada.',
        );
      }
    } catch (e) {
      if (mounted) setState(() => error = '$e');
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: Text(
        widget.post == null ? 'Crear publicación' : 'Editar publicación',
      ),
    ),
    body: FutureBuilder(
      future: locations,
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
                  'No se pudieron cargar las ubicaciones: ${snapshot.error}',
                ),
                TextButton(
                  onPressed: () => setState(
                    () => locations = widget.api.getData('/social/locations'),
                  ),
                  child: const Text('Reintentar'),
                ),
              ],
            ),
          );
        }
        final countries = snapshot.data?['countries'];
        if (countries is! List) {
          return const Center(child: Text('Catálogo de ubicaciones inválido.'));
        }
        final entries = countries.whereType<Map<String, dynamic>>().toList();
        final names = entries
            .map((item) => item['name'])
            .whereType<String>()
            .toList();
        final current = entries.where((item) => item['name'] == country);
        final regions = current.isEmpty
            ? <String>[]
            : (current.first['regions'] as List).whereType<String>().toList();
        return Form(
          key: form,
          child: ListView(
            padding: const EdgeInsets.all(20),
            children: [
              DropdownButtonFormField<String>(
                initialValue: zone,
                decoration: const InputDecoration(labelText: 'Zona'),
                items: const [
                  DropdownMenuItem(value: 'green', child: Text('Verde')),
                  DropdownMenuItem(value: 'blue', child: Text('Azul')),
                ],
                onChanged: busy
                    ? null
                    : (value) => setState(() => zone = value!),
              ),
              DropdownButtonFormField<String>(
                initialValue: names.contains(country) ? country : null,
                decoration: const InputDecoration(labelText: 'País'),
                items: names
                    .map(
                      (value) =>
                          DropdownMenuItem(value: value, child: Text(value)),
                    )
                    .toList(),
                onChanged: busy
                    ? null
                    : (value) => setState(() {
                        country = value;
                        region = null;
                      }),
              ),
              DropdownButtonFormField<String>(
                key: ValueKey(country),
                initialValue: regions.contains(region) ? region : null,
                decoration: const InputDecoration(labelText: 'Región'),
                items: regions
                    .map(
                      (value) =>
                          DropdownMenuItem(value: value, child: Text(value)),
                    )
                    .toList(),
                onChanged: busy
                    ? null
                    : (value) => setState(() => region = value),
              ),
              DropdownButtonFormField<String>(
                initialValue: language,
                decoration: const InputDecoration(labelText: 'Idioma'),
                items: const [
                  DropdownMenuItem(value: 'Español', child: Text('Español')),
                  DropdownMenuItem(value: 'English', child: Text('English')),
                ],
                onChanged: busy
                    ? null
                    : (value) => setState(() => language = value!),
              ),
              DropdownButtonFormField<String>(
                initialValue: privacy,
                decoration: const InputDecoration(labelText: 'Privacidad'),
                items: const [
                  DropdownMenuItem(value: 'public', child: Text('Pública')),
                  DropdownMenuItem(value: 'private', child: Text('Privada')),
                ],
                onChanged: busy
                    ? null
                    : (value) => setState(() => privacy = value!),
              ),
              if (widget.admin)
                DropdownButtonFormField<String>(
                  initialValue: status,
                  decoration: const InputDecoration(labelText: 'Estado'),
                  items: const [
                    DropdownMenuItem(value: 'draft', child: Text('Borrador')),
                    DropdownMenuItem(
                      value: 'published',
                      child: Text('Publicada'),
                    ),
                    DropdownMenuItem(value: 'hidden', child: Text('Oculta')),
                  ],
                  onChanged: busy
                      ? null
                      : (value) => setState(() => status = value!),
                ),
              TextFormField(
                controller: category,
                maxLength: 60,
                decoration: const InputDecoration(labelText: 'Categoría'),
                validator: (value) => value == null || value.trim().isEmpty
                    ? 'Escribe una categoría.'
                    : null,
              ),
              TextFormField(
                controller: content,
                maxLength: 2000,
                maxLines: 5,
                decoration: const InputDecoration(labelText: 'Contenido'),
                validator: (value) => value == null || value.trim().isEmpty
                    ? 'Escribe una publicación.'
                    : null,
              ),
              TextFormField(
                controller: media,
                maxLength: 2048,
                decoration: InputDecoration(
                  labelText: 'URL de imagen (opcional)',
                  helperText: existingImageIsEmbedded
                      ? 'La imagen actual se conservará si dejas este campo vacío.'
                      : null,
                ),
              ),
              if (error != null)
                Text(
                  error!,
                  style: TextStyle(color: Theme.of(context).colorScheme.error),
                ),
              FilledButton(
                onPressed: busy ? null : save,
                child: Text(busy ? 'Guardando...' : 'Guardar'),
              ),
            ],
          ),
        );
      },
    ),
  );
}

class ReportResolutionPage extends StatefulWidget {
  const ReportResolutionPage({
    super.key,
    required this.api,
    required this.report,
  });
  final CowsmoApi api;
  final Map<String, dynamic> report;
  @override
  State<ReportResolutionPage> createState() => _ReportResolutionPageState();
}

class _ReportResolutionPageState extends State<ReportResolutionPage> {
  final note = TextEditingController();
  final reported = TextEditingController(text: '0');
  final reporter = TextEditingController(text: '0');
  String status = 'approved';
  String? error;
  bool busy = false;
  @override
  void dispose() {
    note.dispose();
    reported.dispose();
    reporter.dispose();
    super.dispose();
  }

  Future<void> save() async {
    final a = int.tryParse(reported.text), b = int.tryParse(reporter.text);
    if (a == null || b == null || a < -120 || a > 120 || b < -120 || b > 120) {
      setState(() => error = 'Los ajustes deben ser enteros entre -120 y 120.');
      return;
    }
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Confirmar resolución'),
        content: Text(
          '¿Resolver el reporte y aplicar $a puntos al reportado y $b al reportante?',
        ),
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
    );
    if (confirmed != true || !mounted) return;
    setState(() {
      busy = true;
      error = null;
    });
    try {
      await widget.api.sendData(
        'PATCH',
        '/admin/social/reports/${Uri.encodeComponent('${widget.report['id']}')}/resolve',
        body: {
          'status': status,
          'reported_user_points_change': a,
          'reporter_points_change': b,
          'resolution_note': note.text.trim(),
        },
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
    appBar: AppBar(title: const Text('Resolver reporte')),
    body: ListView(
      padding: const EdgeInsets.all(20),
      children: [
        Text(
          'Reportado: ${widget.report['reported_name'] ?? 'Usuario'}\nMotivo: ${widget.report['reason'] ?? ''}',
        ),
        DropdownButtonFormField<String>(
          initialValue: status,
          decoration: const InputDecoration(labelText: 'Resolución'),
          items: const [
            DropdownMenuItem(value: 'approved', child: Text('Aprobado')),
            DropdownMenuItem(value: 'rejected', child: Text('No aprobado')),
          ],
          onChanged: (value) => setState(() => status = value!),
        ),
        TextField(
          controller: reported,
          keyboardType: const TextInputType.numberWithOptions(signed: true),
          decoration: const InputDecoration(labelText: 'Puntos para reportado'),
        ),
        TextField(
          controller: reporter,
          keyboardType: const TextInputType.numberWithOptions(signed: true),
          decoration: const InputDecoration(
            labelText: 'Puntos para reportante',
          ),
        ),
        TextField(
          controller: note,
          maxLength: 500,
          decoration: const InputDecoration(labelText: 'Nota'),
        ),
        if (error != null)
          Text(
            error!,
            style: TextStyle(color: Theme.of(context).colorScheme.error),
          ),
        FilledButton(
          onPressed: busy ? null : save,
          child: const Text('Resolver'),
        ),
      ],
    ),
  );
}
