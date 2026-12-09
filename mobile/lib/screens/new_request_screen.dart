import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../core/api_client.dart';
import '../models/models.dart';
import 'widgets.dart';

const _maxBytes = 5 * 1024 * 1024;

class _SelectedFile {
  final PlatformFile file;
  final int size;

  const _SelectedFile(this.file, this.size);
}

class NewRequestScreen extends StatefulWidget {
  const NewRequestScreen({super.key});
  @override
  State<NewRequestScreen> createState() => _NewRequestScreenState();
}

class _NewRequestScreenState extends State<NewRequestScreen> {
  final _form = GlobalKey<FormState>();
  final _purpose = TextEditingController();
  List<DocType>? _types;
  String? _loadError;
  DocType? _type;
  int _copies = 1;
  final List<_SelectedFile> _files = [];
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    _loadTypes();
  }

  Future<void> _loadTypes() async {
    setState(() => _loadError = null);
    try {
      final res = await context.read<ApiClient>().get('/api/document-types/');
      _types = (res as List).map((e) => DocType.fromJson(e)).toList();
    } on ApiException catch (e) {
      _loadError = e.message;
    }
    if (mounted) setState(() {});
  }

  Future<void> _pick() async {
    final res = await FilePicker.pickFiles(
      type: FileType.custom,
      allowedExtensions: ['pdf', 'jpg', 'jpeg', 'png'],
    );
    if (res.isEmpty || !mounted) return;
    for (final f in res) {
      if (f.path == null) continue;
      final size = await f.length();
      if (!mounted) return;
      if (size == null) {
        showError(context, 'Could not determine the size of ${f.name}.');
        continue;
      }
      if (size > _maxBytes) {
        if (mounted) showError(context, '${f.name} is larger than 5 MB.');
        continue;
      }
      _files.add(_SelectedFile(f, size));
    }
    setState(() {});
  }

  Future<void> _submit() async {
    if (!_form.currentState!.validate()) return;
    setState(() => _busy = true);
    try {
      await context.read<ApiClient>().multipart('/api/requests/', {
        'document_type': '${_type!.id}',
        'copies': '$_copies',
        'purpose': _purpose.text.trim(),
      }, _files.map((f) => f.file.path!).toList());
      if (!mounted) return;
      showInfo(context, 'Request submitted.');
      Navigator.pop(context, true);
    } catch (e) {
      if (mounted) showError(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('New document request')),
      body: _loadError != null
          ? ErrorView(message: _loadError!, onRetry: _loadTypes)
          : _types == null
          ? const Center(child: CircularProgressIndicator())
          : Form(
              key: _form,
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  DropdownButtonFormField<DocType>(
                    initialValue: _type,
                    decoration: const InputDecoration(
                      labelText: 'Document',
                      border: OutlineInputBorder(),
                    ),
                    items: [
                      for (final t in _types!)
                        DropdownMenuItem(value: t, child: Text(t.name)),
                    ],
                    onChanged: (v) => setState(() => _type = v),
                    validator: (v) => v == null ? 'Choose a document' : null,
                  ),
                  if (_type != null)
                    Card(
                      margin: const EdgeInsets.symmetric(vertical: 12),
                      child: Padding(
                        padding: const EdgeInsets.all(12),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Requirements',
                              style: Theme.of(context).textTheme.titleSmall,
                            ),
                            Text(
                              _type!.requirements.isEmpty
                                  ? 'None listed.'
                                  : _type!.requirements,
                            ),
                            if (_type!.guidelines.isNotEmpty) ...[
                              const SizedBox(height: 8),
                              Text(
                                'Guidelines',
                                style: Theme.of(context).textTheme.titleSmall,
                              ),
                              Text(_type!.guidelines),
                            ],
                            const SizedBox(height: 8),
                            Text('Fee: ₱${_type!.fee}'),
                          ],
                        ),
                      ),
                    ),
                  const SizedBox(height: 12),
                  DropdownButtonFormField<int>(
                    initialValue: _copies,
                    decoration: const InputDecoration(
                      labelText: 'Number of copies',
                      border: OutlineInputBorder(),
                    ),
                    items: [
                      for (var i = 1; i <= 10; i++)
                        DropdownMenuItem(value: i, child: Text('$i')),
                    ],
                    onChanged: (v) => setState(() => _copies = v ?? 1),
                  ),
                  const SizedBox(height: 12),
                  TextFormField(
                    controller: _purpose,
                    maxLength: 255,
                    decoration: const InputDecoration(
                      labelText: 'Purpose',
                      border: OutlineInputBorder(),
                    ),
                    validator: (v) => (v == null || v.trim().length < 3)
                        ? 'State the purpose of your request'
                        : null,
                  ),
                  Text(
                    'Supporting attachments (PDF, JPG, PNG · max 5 MB each)',
                    style: Theme.of(context).textTheme.titleSmall,
                  ),
                  for (var i = 0; i < _files.length; i++)
                    ListTile(
                      dense: true,
                      leading: const Icon(Icons.attach_file),
                      title: Text(
                        _files[i].file.name,
                        overflow: TextOverflow.ellipsis,
                      ),
                      subtitle: Text(
                        '${(_files[i].size / 1024).toStringAsFixed(0)} KB',
                      ),
                      trailing: IconButton(
                        icon: const Icon(Icons.close),
                        onPressed: () => setState(() => _files.removeAt(i)),
                      ),
                    ),
                  Align(
                    alignment: Alignment.centerLeft,
                    child: TextButton.icon(
                      onPressed: _pick,
                      icon: const Icon(Icons.add),
                      label: const Text('Add files'),
                    ),
                  ),
                  const SizedBox(height: 12),
                  FilledButton(
                    onPressed: _busy ? null : _submit,
                    child: _busy
                        ? const SizedBox(
                            height: 18,
                            width: 18,
                            child: CircularProgressIndicator(strokeWidth: 2),
                          )
                        : const Text('Submit request'),
                  ),
                ],
              ),
            ),
    );
  }
}
