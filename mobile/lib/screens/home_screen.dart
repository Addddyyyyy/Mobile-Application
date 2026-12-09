import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../core/api_client.dart';
import '../models/models.dart';
import '../providers/auth_provider.dart';
import 'new_request_screen.dart';
import 'request_detail_screen.dart';
import 'widgets.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _i = 0;

  @override
  Widget build(BuildContext context) {
    final staff = context.watch<AuthProvider>().user!.isStaff;
    final pages = [
      RequestListScreen(key: const ValueKey('requests'), staff: staff),
      const NotificationsScreen(key: ValueKey('notifs')),
      const ProfileScreen(key: ValueKey('profile')),
    ];
    return Scaffold(
      body: pages[_i],
      bottomNavigationBar: NavigationBar(
        selectedIndex: _i,
        onDestinationSelected: (v) => setState(() => _i = v),
        destinations: [
          NavigationDestination(
              icon: const Icon(Icons.list_alt), label: staff ? 'Queue' : 'My requests'),
          const NavigationDestination(icon: Icon(Icons.notifications_outlined), label: 'Updates'),
          const NavigationDestination(icon: Icon(Icons.person_outline), label: 'Profile'),
        ],
      ),
    );
  }
}

class RequestListScreen extends StatefulWidget {
  final bool staff;
  const RequestListScreen({super.key, required this.staff});
  @override
  State<RequestListScreen> createState() => _RequestListScreenState();
}

class _RequestListScreenState extends State<RequestListScreen> {
  final List<RequestSummary> _items = [];
  int _page = 1;
  bool _loading = true, _hasMore = false;
  String? _error, _status;
  bool _mine = false;
  final _fmt = DateFormat('MMM d, y');

  @override
  void initState() {
    super.initState();
    _load(reset: true);
  }

  Future<void> _load({bool reset = false}) async {
    if (reset) {
      _page = 1;
      _items.clear();
    }
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final res = await context.read<ApiClient>().get('/api/requests/', {
        'page': '$_page',
        if (_status != null) 'status': _status!,
        if (_mine) 'assigned': 'me',
      });
      _items.addAll((res['results'] as List).map((e) => RequestSummary.fromJson(e)));
      _hasMore = res['next'] != null;
    } on ApiException catch (e) {
      _error = e.message;
    } catch (_) {
      _error = 'Unexpected response from the server.';
    }
    if (mounted) setState(() => _loading = false);
  }

  Future<void> _open(int id) async {
    await Navigator.push(context, MaterialPageRoute(builder: (_) => RequestDetailScreen(id: id)));
    if (mounted) _load(reset: true);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(widget.staff ? 'Processing queue' : 'My requests')),
      floatingActionButton: widget.staff
          ? null
          : FloatingActionButton.extended(
              icon: const Icon(Icons.add),
              label: const Text('New request'),
              onPressed: () async {
                final created = await Navigator.push<bool>(
                    context, MaterialPageRoute(builder: (_) => const NewRequestScreen()));
                if (created == true && mounted) _load(reset: true);
              },
            ),
      body: Column(children: [
        if (widget.staff)
          SizedBox(
            height: 52,
            child: ListView(scrollDirection: Axis.horizontal, padding: const EdgeInsets.symmetric(horizontal: 8), children: [
              Padding(
                padding: const EdgeInsets.all(4),
                child: FilterChip(
                    label: const Text('Assigned to me'),
                    selected: _mine,
                    onSelected: (v) {
                      _mine = v;
                      _load(reset: true);
                    }),
              ),
              for (final e in [null, ...statusLabels.keys])
                Padding(
                  padding: const EdgeInsets.all(4),
                  child: ChoiceChip(
                    label: Text(e == null ? 'All' : statusLabels[e]!),
                    selected: _status == e,
                    onSelected: (_) {
                      _status = e;
                      _load(reset: true);
                    },
                  ),
                ),
            ]),
          ),
        Expanded(child: _body()),
      ]),
    );
  }

  Widget _body() {
    if (_loading && _items.isEmpty) return const Center(child: CircularProgressIndicator());
    if (_error != null && _items.isEmpty) return ErrorView(message: _error!, onRetry: () => _load(reset: true));
    if (_items.isEmpty) {
      return EmptyView(widget.staff ? 'No requests match this filter.' : 'No requests yet. Tap "New request".');
    }
    return RefreshIndicator(
      onRefresh: () => _load(reset: true),
      child: ListView.separated(
        padding: const EdgeInsets.only(bottom: 90),
        itemCount: _items.length + 1,
        separatorBuilder: (_, __) => const Divider(height: 1),
        itemBuilder: (_, i) {
          if (i == _items.length) {
            if (!_hasMore) return const SizedBox.shrink();
            return Padding(
              padding: const EdgeInsets.all(12),
              child: OutlinedButton(
                onPressed: _loading ? null : () { _page++; _load(); },
                child: const Text('Load more'),
              ),
            );
          }
          final r = _items[i];
          return ListTile(
            onTap: () => _open(r.id),
            title: Text(r.number, style: const TextStyle(fontWeight: FontWeight.w600)),
            subtitle: Text(widget.staff
                ? '${r.studentName} · ${r.docName} ×${r.copies}\n${_fmt.format(r.createdAt)}'
                : '${r.docName} ×${r.copies}\n${_fmt.format(r.createdAt)}'),
            isThreeLine: true,
            trailing: StatusChip(r.status),
          );
        },
      ),
    );
  }
}

class NotificationsScreen extends StatefulWidget {
  const NotificationsScreen({super.key});
  @override
  State<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> {
  List<NotificationItem>? _items;
  String? _error;
  final _fmt = DateFormat('MMM d, h:mm a');

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() => _error = null);
    try {
      final res = await context.read<ApiClient>().get('/api/notifications/');
      _items = (res['results'] as List).map((e) => NotificationItem.fromJson(e)).toList();
    } on ApiException catch (e) {
      _error = e.message;
    }
    if (mounted) setState(() {});
  }

  Future<void> _tap(NotificationItem n) async {
    final api = context.read<ApiClient>();
    if (!n.isRead) {
      try {
        await api.post('/api/notifications/${n.id}/read/');
      } catch (e) {
        if (mounted) showError(context, e);
        return;
      }
    }
    if (n.requestId != null && mounted) {
      await Navigator.push(context, MaterialPageRoute(builder: (_) => RequestDetailScreen(id: n.requestId!)));
    }
    if (mounted) _load();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Updates'), actions: [
        TextButton(
          onPressed: () async {
            final api = context.read<ApiClient>();
            try {
              await api.post('/api/notifications/read-all/');
              if (mounted) _load();
            } catch (e) {
              if (context.mounted) showError(context, e);
            }
          },
          child: const Text('Mark all read'),
        ),
      ]),
      body: _error != null
          ? ErrorView(message: _error!, onRetry: _load)
          : _items == null
              ? const Center(child: CircularProgressIndicator())
              : _items!.isEmpty
                  ? const EmptyView('No notifications yet.', icon: Icons.notifications_none)
                  : RefreshIndicator(
                      onRefresh: _load,
                      child: ListView.separated(
                        itemCount: _items!.length,
                        separatorBuilder: (_, __) => const Divider(height: 1),
                        itemBuilder: (_, i) {
                          final n = _items![i];
                          return ListTile(
                            onTap: () => _tap(n),
                            leading: Icon(n.isRead ? Icons.notifications_none : Icons.notifications_active,
                                color: n.isRead ? Colors.grey : Theme.of(context).colorScheme.primary),
                            title: Text(n.message,
                                style: TextStyle(fontWeight: n.isRead ? FontWeight.normal : FontWeight.bold)),
                            subtitle: Text(_fmt.format(n.at)),
                          );
                        },
                      ),
                    ),
    );
  }
}

class ProfileScreen extends StatelessWidget {
  const ProfileScreen({super.key});

  Future<void> _edit(BuildContext context, AppUser u) async {
    final email = TextEditingController(text: u.email);
    final phone = TextEditingController(text: u.phone);
    final course = TextEditingController(text: u.course);
    final ok = await showDialog<bool>(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text('Edit profile'),
        content: SingleChildScrollView(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            TextField(controller: email, decoration: const InputDecoration(labelText: 'Email')),
            TextField(controller: phone, decoration: const InputDecoration(labelText: 'Mobile number')),
            if (!u.isStaff) TextField(controller: course, decoration: const InputDecoration(labelText: 'Course')),
          ]),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('Cancel')),
          FilledButton(onPressed: () => Navigator.pop(context, true), child: const Text('Save')),
        ],
      ),
    );
    if (ok == true && context.mounted) {
      try {
        await context.read<AuthProvider>().updateProfile(
            {'email': email.text.trim(), 'phone': phone.text.trim(), if (!u.isStaff) 'course': course.text.trim()});
        if (context.mounted) showInfo(context, 'Profile updated.');
      } catch (e) {
        if (context.mounted) showError(context, e);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final u = context.watch<AuthProvider>().user!;
    Widget row(String l, String v) => ListTile(dense: true, title: Text(l), subtitle: Text(v.isEmpty ? '—' : v));
    return Scaffold(
      appBar: AppBar(title: const Text('Profile')),
      body: ListView(children: [
        const SizedBox(height: 16),
        const CircleAvatar(radius: 36, child: Icon(Icons.person, size: 40)),
        const SizedBox(height: 8),
        Center(child: Text(u.fullName, style: Theme.of(context).textTheme.titleLarge)),
        Center(child: Text(u.role == 'student' ? 'Student' : (u.role == 'admin' ? 'Administrator' : 'Records Personnel'))),
        const Divider(height: 32),
        row('Username', u.username),
        if (!u.isStaff) row('Student ID', u.studentId),
        if (!u.isStaff) row('Course', u.course),
        row('Email', u.email),
        row('Mobile number', u.phone),
        Padding(
          padding: const EdgeInsets.all(16),
          child: Column(children: [
            OutlinedButton.icon(onPressed: () => _edit(context, u), icon: const Icon(Icons.edit), label: const Text('Edit profile')),
            const SizedBox(height: 8),
            FilledButton.icon(
              style: FilledButton.styleFrom(backgroundColor: Colors.red.shade700),
              onPressed: () async {
                try {
                  await context.read<AuthProvider>().logout();
                } catch (e) {
                  if (context.mounted) showError(context, e);
                }
              },
              icon: const Icon(Icons.logout),
              label: const Text('Log out'),
            ),
          ]),
        ),
      ]),
    );
  }
}
