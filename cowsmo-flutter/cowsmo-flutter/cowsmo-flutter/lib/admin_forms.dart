import 'package:flutter/material.dart';

import 'api.dart';

class AdminCreationPage extends StatefulWidget {
  const AdminCreationPage({
    super.key,
    required this.api,
    required this.article,
  });
  final CowsmoApi api;
  final bool article;
  @override
  State<AdminCreationPage> createState() => _AdminCreationPageState();
}

class _AdminCreationPageState extends State<AdminCreationPage> {
  final form = GlobalKey<FormState>();
  final title = TextEditingController(),
      slug = TextEditingController(),
      category = TextEditingController(text: 'Universo');
  final content = TextEditingController();
  DateTime? start, end;
  late String status = widget.article ? 'draft' : 'scheduled';
  bool busy = false;
  String? error;

  @override
  void dispose() {
    title.dispose();
    slug.dispose();
    category.dispose();
    content.dispose();
    super.dispose();
  }

  Future<void> pickDate(bool isStart) async {
    final now = DateTime.now();
    final date = await showDatePicker(
      context: context,
      initialDate: (isStart ? start : end) ?? now,
      firstDate: DateTime(2000),
      lastDate: DateTime(2100),
    );
    if (date == null || !mounted) return;
    final time = await showTimePicker(
      context: context,
      initialTime: TimeOfDay.now(),
    );
    if (time == null || !mounted) return;
    setState(() {
      final value = DateTime(
        date.year,
        date.month,
        date.day,
        time.hour,
        time.minute,
      );
      if (isStart) {
        start = value;
      } else {
        end = value;
      }
    });
  }

  Future<void> save() async {
    if (!form.currentState!.validate()) return;
    if (!widget.article &&
        (start == null || end == null || !end!.isAfter(start!))) {
      setState(
        () => error =
            'Selecciona fechas válidas; el fin debe ser posterior al inicio.',
      );
      return;
    }
    setState(() {
      busy = true;
      error = null;
    });
    try {
      await widget.api.sendData(
        'POST',
        widget.article ? '/admin/wiki/articles' : '/admin/seasons',
        body: widget.article
            ? {
                'title': title.text.trim(),
                'slug': slug.text.trim(),
                'category': category.text.trim(),
                'content': content.text.trim(),
                'status': status,
              }
            : {
                'name': title.text.trim(),
                'description': content.text.trim(),
                'start_date': start!.toUtc().toIso8601String(),
                'end_date': end!.toUtc().toIso8601String(),
                'status': status,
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
    appBar: AppBar(
      title: Text(widget.article ? 'Crear artículo Wiki' : 'Crear temporada'),
    ),
    body: Form(
      key: form,
      child: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          TextFormField(
            controller: title,
            maxLength: widget.article ? 160 : 100,
            decoration: InputDecoration(
              labelText: widget.article ? 'Título' : 'Nombre',
            ),
            validator: (value) => value == null || value.trim().length < 3
                ? 'Escribe al menos 3 caracteres.'
                : null,
          ),
          if (widget.article) ...[
            TextFormField(
              controller: slug,
              decoration: const InputDecoration(labelText: 'Slug'),
              validator: (value) =>
                  value == null ||
                      !RegExp(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
                          .hasMatch(value.trim())
                  ? 'Usa minúsculas, números y guiones.'
                  : null,
            ),
            TextFormField(
              controller: category,
              decoration: const InputDecoration(labelText: 'Categoría'),
              validator: (value) => value == null || value.trim().isEmpty
                  ? 'Escribe una categoría.'
                  : null,
            ),
          ],
          TextFormField(
            controller: content,
            maxLines: 5,
            decoration: InputDecoration(
              labelText: widget.article ? 'Contenido' : 'Descripción',
            ),
            validator: (value) =>
                widget.article && (value == null || value.trim().isEmpty)
                ? 'Escribe el contenido.'
                : null,
          ),
          if (!widget.article) ...[
            ListTile(
              title: Text('Inicio: ${start?.toString() ?? 'No seleccionado'}'),
              trailing: const Icon(Icons.calendar_today),
              onTap: busy ? null : () => pickDate(true),
            ),
            ListTile(
              title: Text('Fin: ${end?.toString() ?? 'No seleccionado'}'),
              trailing: const Icon(Icons.calendar_today),
              onTap: busy ? null : () => pickDate(false),
            ),
          ],
          DropdownButtonFormField<String>(
            initialValue: status,
            decoration: const InputDecoration(labelText: 'Estado'),
            items:
                (widget.article
                        ? ['draft', 'pending_review', 'published']
                        : ['scheduled', 'active'])
                    .map(
                      (value) => DropdownMenuItem(
                        value: value,
                        child: Text(switch (value) {
                          'draft' => 'Borrador',
                          'pending_review' => 'En revisión',
                          'published' => 'Publicado',
                          'scheduled' => 'Programada',
                          _ => 'Activa',
                        }),
                      ),
                    )
                    .toList(),
            onChanged: busy ? null : (value) => setState(() => status = value!),
          ),
          if (error != null)
            Text(
              error!,
              style: TextStyle(color: Theme.of(context).colorScheme.error),
            ),
          FilledButton(
            onPressed: busy ? null : save,
            child: const Text('Crear'),
          ),
        ],
      ),
    ),
  );
}
