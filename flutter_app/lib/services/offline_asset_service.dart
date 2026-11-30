import '../config/french_cards.dart';
import '../config/release_history.dart';
import '../models/card_item.dart';
import '../models/version_info.dart';

/// Accès hors ligne aux données embarquées (aucun backend, aucun Render).
class OfflineAssetService {
  const OfflineAssetService();

  VersionInfo localVersion() => VersionInfo.fromManifest();

  List<CardItem> featuredCards() => FrenchCards.featuredKeys
      .map((key) => CardItem.fromKey(key))
      .toList(growable: false);

  List<InstallableRelease> installables() => ReleaseHistory.installables;

  List<String> sourceOnlyTags() => ReleaseHistory.sourceOnlyTags;

  String cardName(String key) => FrenchCards.name(key);
}
