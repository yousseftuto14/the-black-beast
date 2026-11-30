import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../theme/app_theme.dart';

/// Identité dorée animée : halo pulsé + couronne calligraphique, 100 % en Dart.
///
/// Aucun asset binaire n'est ajouté, renommé ou dupliqué : le tracé de la
/// couronne reprend exactement le symbole `#crown-symbol` de l'application web
/// (`mobile/www/index.html`). La rotation continue est remplacée par une
/// oscillation douce de ±5° afin que la couronne reste toujours à l'endroit
/// (une couronne à l'envers serait un logo mal placé).
class GoldenBeastLogo extends StatefulWidget {
  const GoldenBeastLogo({super.key, this.size = 96});

  /// Diamètre souhaité du halo, plafonné à la largeur disponible.
  final double size;

  @override
  State<GoldenBeastLogo> createState() => _GoldenBeastLogoState();
}

class _GoldenBeastLogoState extends State<GoldenBeastLogo>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;
  bool _reduceMotion = false;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 4),
    );
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final reduce = MediaQuery.of(context).disableAnimations;
    if (reduce != _reduceMotion) {
      _reduceMotion = reduce;
      if (reduce) {
        _controller
          ..stop()
          ..value = 0;
      }
    }
    // Premier passage (et retours de reduced-motion) : (re)démarre la boucle.
    if (!reduce && !_controller.isAnimating) {
      _controller.repeat();
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    // Écrans étroits (320 px et moins) : le logo ne déborde jamais.
    final available = MediaQuery.sizeOf(context).width - 32;
    final size = math.max(24.0, math.min(widget.size, available));

    return Semantics(
      label: 'Logo animé The Golden Beast',
      child: AnimatedBuilder(
        animation: _controller,
        builder: (context, _) {
          final phase = _controller.value * 2 * math.pi;
          final pulse = _reduceMotion ? 0.5 : 0.5 + 0.5 * math.sin(phase);
          final tilt = _reduceMotion ? 0.0 : 0.087 * math.sin(phase);

          return Container(
            width: size,
            height: size,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              gradient: AppTheme.goldGradient,
              boxShadow: <BoxShadow>[
                BoxShadow(
                  color: AppTheme.gold.withValues(alpha: 0.35 + pulse * 0.4),
                  blurRadius: 12 + pulse * 18,
                  spreadRadius: 1 + pulse * 3,
                ),
              ],
            ),
            child: Center(
              child: Transform.rotate(
                angle: tilt,
                child: CustomPaint(
                  // Ratio 4:3 identique au viewBox 120x90 du symbole web.
                  size: Size(size * 0.6, size * 0.45),
                  painter: const _GoldenCrownPainter(),
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}

/// Couronne calligraphique dessinée à partir du tracé SVG existant.
///
/// Rien n'est inventé : seuls les aplats sont adaptés au halo doré afin de
/// garantir un contraste suffisant (ivoire + contour or foncé).
class _GoldenCrownPainter extends CustomPainter {
  const _GoldenCrownPainter();

  static const _stroke = Color(0xFF5C3D00);
  static const _shine = Color(0xFFFFF3C4);
  static const _gem = Color(0xFFFFE9A8);

  @override
  void paint(Canvas canvas, Size size) {
    canvas.save();
    canvas.scale(size.width / 120, size.height / 90);

    final body = Path()
      ..moveTo(12, 70)
      ..cubicTo(6, 48, 8, 24, 14, 14)
      ..cubicTo(22, 26, 30, 34, 38, 38)
      ..cubicTo(44, 22, 52, 8, 60, 6)
      ..cubicTo(68, 8, 76, 22, 82, 38)
      ..cubicTo(90, 34, 98, 26, 106, 14)
      ..cubicTo(112, 24, 114, 48, 108, 70)
      ..close();

    canvas.drawPath(
      body,
      Paint()
        ..shader = const LinearGradient(
          colors: <Color>[Colors.white, _shine, _gem],
          stops: <double>[0, 0.5, 1],
        ).createShader(const Rect.fromLTWH(0, 0, 120, 90)),
    );

    final outline = Paint()
      ..color = _stroke
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.5
      ..strokeJoin = StrokeJoin.round;
    canvas.drawPath(body, outline);

    final band = Path()
      ..moveTo(10, 62)
      ..quadraticBezierTo(60, 84, 110, 62);
    canvas.drawPath(band, outline..strokeWidth = 4);

    final highlight = Paint()
      ..color = _shine
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round;
    canvas.drawPath(
      Path()
        ..moveTo(20, 72)
        ..quadraticBezierTo(60, 88, 100, 72),
      highlight..strokeWidth = 2,
    );
    canvas.drawPath(
      Path()
        ..moveTo(38, 55)
        ..quadraticBezierTo(60, 69, 82, 55),
      highlight..strokeWidth = 2,
    );
    canvas.drawPath(
      Path()
        ..moveTo(52, 32)
        ..quadraticBezierTo(60, 24, 68, 32),
      highlight..strokeWidth = 1.5,
    );

    for (final jewel in const <Offset>[
      Offset(60, 20),
      Offset(27, 41),
      Offset(93, 41),
    ]) {
      final center = jewel.dx == 60;
      final radius = center ? 6.0 : 4.0;
      canvas.drawCircle(
        jewel,
        radius,
        Paint()..color = center ? Colors.white : _gem,
      );
      canvas.drawCircle(
        jewel,
        radius,
        Paint()
          ..color = const Color(0xFF8A5A00)
          ..style = PaintingStyle.stroke
          ..strokeWidth = center ? 2 : 1.5,
      );
    }

    canvas.restore();
  }

  @override
  bool shouldRepaint(covariant _GoldenCrownPainter oldDelegate) => false;
}
