import 'package:flutter/material.dart';
import 'app.dart';
import 'screens/settings_screen.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await ThemePreference.load();
  runApp(const GoldenBeastApp());
}
