import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:records_office/core/api_client.dart';
import 'package:records_office/main.dart';
import 'package:records_office/providers/auth_provider.dart';

void main() {
  testWidgets('shows the sign-in screen when there is no session', (tester) async {
    final api = ApiClient();
    final auth = AuthProvider(api)..booting = false;

    await tester.pumpWidget(
      MultiProvider(
        providers: [
          Provider<ApiClient>.value(value: api),
          ChangeNotifierProvider<AuthProvider>.value(value: auth),
        ],
        child: const RecordsApp(),
      ),
    );

    expect(find.text('Records Office'), findsOneWidget);
    expect(find.text('Sign in'), findsOneWidget);
  });
}
