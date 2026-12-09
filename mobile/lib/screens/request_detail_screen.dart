import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../core/api_client.dart';
import '../core/config.dart';
import '../models/models.dart';
import '../providers/auth_provider.dart';
import 'widgets.dart';

const _actionLabels = {
  'under_verification': 'Start verification',
  'for_processing': 'Approve for processing',
  'ready_for_release': 'Mark ready for release',
  'rejected': 'Reject request',
  'released': 'Record release',
};

class RequestDetailScreen extends StatefulWidget {
  final int id;
  const RequestDetailScreen({super.key, required this.id});
  @override
  State<RequestDetailScreen> createState() => _RequestDetailScreenState();
}

class _RequestDetailScreenState extends State<RequestDetailScreen> {
  RequestDetail? _d;
  String? _error;
  bool _busy = false;
  final _fmt = DateFormat('MMM d, y h:mm a');

  ApiClient get _api => context.read<ApiClient>();

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() => _error = null);
    try {
      _d = RequestDetail.fromJson(await _api.get('/api/requests/${widget.id}/'));
    } on ApiException catch (e) {
      _error = e.message;
    } catch (_) {
      _error = 'Unexpected response from the server.';
    }
    if (mounted) setState(() {});
  }

  Future<void> _act(Future<dynamic> Function() call, String okMessage) async {
    setState(() => _busy = true);
    try {
      _d = RequestDetail.fromJson(await call());
      if (mounted) showInfo(context, okMessage);
    } catch (e) {
      if (mounted) showError(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<String?> _askText(String title, {bool required = false}) {
    final c = TextEditingController();
    return showDialog<String>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(title),
        content: TextField(controller: c, maxLines: 3, decoration: const InputDecoration(border: OutlineInputBorder())),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Cancel')),
          FilledButton(
            onPressed: () {
              if (required && c.text.trim().isEmpty) return;
              Navigator.pop(ctx, c.text.trim());
            },
            child: const Text('Confirm'),
          ),
        ],
      ),
    );
  }

  Future<void> _transition(String target) async {
    if (target == 'released') return _release();
    String note = '';
    if (target == 'rejected') {
      final reason = await _askText('Reason for rejection', required: true);
      if (reason == null) return;
      note = reason;
    }
    await _act(() => _api.post('/api/requests/${widget.id}/transition/', {'status': target, 'note': note}),
        'Status updated.');
  }

  Future<void> _release() async {
    final name = TextEditingController(text: _d!.summary.studentName);
    String method = 'pickup';
    final note = TextEditingController();
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setS) => AlertDialog(
          title: const Text('Record release'),
          content: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              TextField(controller: name, decoration: const InputDecoration(labelText: 'Recipient name')),
              DropdownButtonFormField<String>(
                initialValue: method,
                decoration: const InputDecoration(labelText: 'Delivery method'),
                items: const [
                  DropdownMenuItem(value: 'pickup', child: Text('Pick-up at Records Office')),
                  DropdownMenuItem(value: 'courier', child: Text('Courier')),
                  DropdownMenuItem(value: 'email', child: Text('Email (electronic copy)')),
                ],
                onChanged: (v) => setS(() => method = v ?? 'pickup'),
              ),
              TextField(controller: note, decoration: const InputDecoration(labelText: 'Note (optional)')),
            ]),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
            FilledButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Release')),
          ],
        ),
      ),
    );
    if (ok != true) return;
    await _act(
        () => _api.post('/api/requests/${widget.id}/release/', {
              'recipient_name': name.text.trim(),
              'delivery_method': method,
              'note': note.text.trim(),
            }),
        'Release recorded.');
  }

  Future<void> _assignToMe() async {
    final me = context.read<AuthProvider>().user!;
    await _act(() => _api.post('/api/requests/${widget.id}/assign/', {'assignee': me.id}), 'Assigned to you.');
  }

  Future<void> _addFiles() async {
    final res = await FilePicker.pickFiles(
      type: FileType.custom,
      allowedExtensions: ['pdf', 'jpg', 'jpeg', 'png'],
    );
    if (res.isEmpty || !mounted) return;
    final paths = <String>[];
    for (final file in res) {
      final path = file.path;
      final size = await file.length();
      if (!mounted) return;
      if (path == null || size == null || size > 5 * 1024 * 1024) {
        showError(context, 'Each file must be accessible and no larger than 5 MB.');
        continue;
      }
      paths.add(path);
    }
    if (paths.isEmpty) {
      if (mounted) showError(context, 'No valid files selected (max 5 MB each).');
      return;
    }
    await _act(() => _api.multipart('/api/requests/${widget.id}/attachments/', {}, paths), 'Files uploaded.');
  }

  void _preview(AttachmentItem a) {
    if (!a.isImage) {
      showInfo(context, 'PDF files can be reviewed by staff in the web portal.');
      return;
    }
    showDialog(
      context: context,
      builder: (_) => Dialog(
        child: InteractiveViewer(
          child: Image.network('$kBaseUrl${Uri.parse(a.url).path}', headers: _api.headers,
              errorBuilder: (_, __, ___) => const Padding(padding: EdgeInsets.all(24), child: Text('Could not load image.'))),
        ),
      ),
    );
  }

  Widget _section(String title, List<Widget> children) => Card(
        margin: const EdgeInsets.only(bottom: 12),
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(title, style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            ...children,
          ]),
        ),
      );

  @override
  Widget build(BuildContext context) {
    final user = context.watch<AuthProvider>().user!;
    return Scaffold(
      appBar: AppBar(title: Text(_d?.summary.number ?? 'Request')),
      body: _error != null
          ? ErrorView(message: _error!, onRetry: _load)
          : _d == null
              ? const Center(child: CircularProgressIndicator())
              : RefreshIndicator(onRefresh: _load, child: _content(user)),
    );
  }

  Widget _content(AppUser user) {
    final d = _d!;
    final s = d.summary;
    final canAddFiles = !user.isStaff && (s.status == 'submitted' || s.status == 'under_verification');
    final showRelease = s.status == 'ready_for_release' || s.status == 'released';
    return ListView(padding: const EdgeInsets.all(16), children: [
      Row(children: [StatusChip(s.status), const Spacer(), if (_busy) const CircularProgressIndicator()]),
      const SizedBox(height: 8),
      _section('Request', [
        Text('${d.docType.name} × ${s.copies}'),
        Text('Purpose: ${s.purpose}'),
        if (user.isStaff) Text('Student: ${s.studentName} (${s.studentId})'),
        Text('Submitted: ${_fmt.format(s.createdAt)}'),
        Text('Handled by: ${s.assignedTo.isEmpty ? 'Unassigned' : s.assignedTo}'),
      ]),
      if (s.status == 'rejected' && d.rejectionReason.isNotEmpty)
        _section('Reason for rejection', [Text(d.rejectionReason, style: const TextStyle(color: Colors.red))]),
      if (showRelease)
        _section('Release', [
          if (d.docType.releaseInstructions.isNotEmpty) Text(d.docType.releaseInstructions),
          if (d.release != null) ...[
            const SizedBox(height: 6),
            Text('Released ${_fmt.format(d.release!.at)}'),
            Text('Recipient: ${d.release!.recipient}'),
            Text('Method: ${d.release!.method}'),
          ],
        ]),
      if (user.isStaff && d.allowedTransitions.isNotEmpty)
        _section('Actions', [
          if (s.assignedTo != user.fullName)
            OutlinedButton.icon(onPressed: _busy ? null : _assignToMe, icon: const Icon(Icons.person_add), label: const Text('Assign to me')),
          for (final t in d.allowedTransitions)
            Padding(
              padding: const EdgeInsets.only(top: 8),
              child: FilledButton(
                style: t == 'rejected' ? FilledButton.styleFrom(backgroundColor: Colors.red.shade700) : null,
                onPressed: _busy ? null : () => _transition(t),
                child: Text(_actionLabels[t] ?? t),
              ),
            ),
        ]),
      _section('Attachments', [
        if (d.attachments.isEmpty) const Text('No files attached.'),
        for (final a in d.attachments)
          ListTile(
            dense: true,
            contentPadding: EdgeInsets.zero,
            leading: Icon(a.isImage ? Icons.image : Icons.picture_as_pdf),
            title: Text(a.name, overflow: TextOverflow.ellipsis),
            subtitle: Text('${(a.size / 1024).toStringAsFixed(0)} KB'),
            onTap: () => _preview(a),
          ),
        if (canAddFiles)
          TextButton.icon(onPressed: _busy ? null : _addFiles, icon: const Icon(Icons.upload_file), label: const Text('Add more files')),
      ]),
      _section('Status history', [
        for (final h in d.history.reversed)
          ListTile(
            dense: true,
            contentPadding: EdgeInsets.zero,
            leading: Icon(Icons.circle, size: 12, color: statusColor(h.toStatus)),
            title: Text('${statusLabels[h.toStatus] ?? h.toStatus} · ${h.actor}'),
            subtitle: Text('${_fmt.format(h.at)}${h.note.isEmpty ? '' : '\n${h.note}'}'),
          ),
      ]),
    ]);
  }
}
