import '../config/french_cards.dart';

class CardItem {
  final String key;
  final String name;
  final int level;

  const CardItem({
    required this.key,
    required this.name,
    required this.level,
  });

  /// Construit une carte à partir d'une clé historique, en résolvant le nom
  /// français officiel. La clé n'est jamais renommée.
  factory CardItem.fromKey(String key, {int level = 1}) => CardItem(
        key: key,
        name: FrenchCards.name(key),
        level: level,
      );

  factory CardItem.fromJson(Map<String, dynamic> json) {
    final key = (json['key'] ?? '').toString();
    final rawName = (json['name'] ?? json['label'] ?? '').toString();
    return CardItem(
      key: key,
      name: rawName.isEmpty ? FrenchCards.name(key) : rawName,
      level: int.tryParse('${json['level'] ?? 0}') ?? 0,
    );
  }
}
