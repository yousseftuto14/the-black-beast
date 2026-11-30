import 'package:http/http.dart' as http;

import '../config/app_config.dart';

/// Effectue une requête GET en flux, avec le délai d'attente centralisé.
///
/// Le client est fourni par l'appelant afin qu'il puisse être fermé
/// proprement une fois le flux entièrement consommé.
Future<http.StreamedResponse> httpGetStream(
  Uri url, {
  required http.Client client,
}) =>
    client
        .send(http.Request('GET', url))
        .timeout(AppConfig.networkTimeout);
