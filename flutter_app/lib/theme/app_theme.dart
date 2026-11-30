import 'package:flutter/material.dart';

/// Identité visuelle dorée, conservée telle quelle de la version WebView.
class AppTheme {
  static const gold = Color(0xFFC58B12);
  static const deepGold = Color(0xFF7A5200);
  static const cream = Color(0xFFFFF8E6);
  static const darkGold = Color(0xFF4A3300);

  /// Or clair : seul doré lisible sur un fond sombre (texte et icônes).
  static const brightGold = Color(0xFFFFE9B0);

  /// Encre sombre : fond du thème sombre et texte posé sur l'or.
  /// Contraste 6,1:1 avec [gold] (le blanc n'offre que 3,0:1).
  static const ink = Color(0xFF1B1508);

  /// Dégradé animé utilisé par le logo (effet « bête dorée »).
  static const LinearGradient goldGradient = LinearGradient(
    colors: <Color>[Color(0xFFFBE6A2), gold, deepGold],
    stops: <double>[0.0, 0.55, 1.0],
  );

  /// Doré adapté au fond courant : sombre en thème clair, clair en sombre.
  static Color goldText(BuildContext context) =>
      Theme.of(context).brightness == Brightness.dark ? brightGold : deepGold;

  static ThemeData light() => ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: gold,
          primary: gold,
        ).copyWith(onPrimary: ink, onSurface: ink),
        scaffoldBackgroundColor: cream,
        appBarTheme: const AppBarTheme(
          backgroundColor: deepGold,
          foregroundColor: Colors.white,
        ),
        navigationBarTheme: NavigationBarThemeData(
          indicatorColor: brightGold,
          iconTheme: WidgetStateProperty.resolveWith<IconThemeData>(
            (states) => IconThemeData(
              color: states.contains(WidgetState.selected)
                  ? deepGold
                  : Colors.grey.shade700,
            ),
          ),
        ),
      );

  static ThemeData dark() => ThemeData(
        useMaterial3: true,
        brightness: Brightness.dark,
        colorScheme: ColorScheme.fromSeed(
          seedColor: gold,
          brightness: Brightness.dark,
          primary: gold,
        ).copyWith(onPrimary: ink, onSurface: cream),
        scaffoldBackgroundColor: ink,
        appBarTheme: const AppBarTheme(
          backgroundColor: darkGold,
          foregroundColor: Colors.white,
        ),
      );
}
