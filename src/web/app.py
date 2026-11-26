"""Application web minimaliste partageant exactement la logique du CLI."""

from __future__ import annotations

from typing import Any

from ..analysis import analyze_battles, analyze_deck
from ..api.exceptions import ClashRoyaleError
from ..builder import DeckGenerator, DeckSuggestion, KB
from ..cli import _load
from ..reporting import build_diagnostic, format_decks, format_diagnostic

PAGE = """<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Clash Royale - AI Deck Builder</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 980px; margin: 2rem auto; padding: 0 1rem; color: #1f2937; }
    h1 { color: #7c3aed; }
    form { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 1.2rem; }
    label { display: block; margin: .7rem 0 .25rem; font-weight: 600; }
    input[type=text] { width: 100%; padding: .5rem; border: 1px solid #cbd5e1; border-radius: 6px; box-sizing: border-box; }
    .row { display: flex; gap: 1rem; flex-wrap: wrap; }
    .row > div { flex: 1 1 220px; }
    button { margin-top: 1rem; padding: .6rem 1.2rem; border: 0; border-radius: 6px; background: #7c3aed; color: white; cursor: pointer; }
    button.alt { background: #0ea5e9; }
    pre { background: #0f172a; color: #e2e8f0; padding: 1rem; border-radius: 10px; overflow-x: auto; white-space: pre-wrap; }
    .error { color: #b91c1c; background: #fee2e2; padding: .8rem; border-radius: 6px; }
    small { color: #64748b; }
  </style>
</head>
<body>
  <h1>Clash Royale - Analyse & Générateur de decks</h1>
  <small>Mode hors ligne : données fictives intégrées, aucun token nécessaire.</small>
  <form method="post">
    <label for="tag">Tag joueur</label>
    <input id="tag" name="tag" type="text" value="{{ tag }}" placeholder="#QGRJ0CY">

    <div class="row">
      <div>
        <label for="lock">Cartes à verrouiller</label>
        <input id="lock" name="lock" type="text" value="{{ lock }}" placeholder="hog_rider, musketeer">
      </div>
      <div>
        <label for="exclude">Cartes à exclure</label>
        <input id="exclude" name="exclude" type="text" value="{{ exclude }}" placeholder="sparky, golem">
      </div>
    </div>

    <label><input name="offline" type="checkbox" {{ 'checked' if offline else '' }}> Mode hors ligne</label>
    <br>
    <button name="action" value="analyze">Analyser le compte</button>
    <button class="alt" name="action" value="decks">Générer des decks</button>
  </form>

  {% if error %}<p class="error">{{ error }}</p>{% endif %}
  {% if result %}<h2>Résultat</h2><pre>{{ result }}</pre>{% endif %}
</body>
</html>
"""


def _split(value: str) -> list[str]:
    return [item.strip() for item in value.replace(";", ",").split(",") if item.strip()]


def _analyze(tag: str, offline: bool) -> str:
    profile, catalog, battles_raw = _load(tag, offline)
    kb = KB.with_catalog(catalog)
    return format_diagnostic(
        profile,
        analyze_deck(profile.current_deck, profile, kb=kb),
        analyze_battles(battles_raw, kb=kb),
    )


def _decks(
    tag: str,
    offline: bool,
    locked: list[str],
    excluded: list[str],
    count: int = 3,
    strategy: str | None = None,
) -> list[DeckSuggestion]:
    profile, catalog, _ = _load(tag, offline, with_battles=False)
    return DeckGenerator(profile.cards, catalog, kb=KB.with_catalog(catalog)).generate(
        locked=locked, excluded=excluded, count=count, strategy=strategy
    )


def create_app() -> Any:
    """Fabrique l'application Flask (import paresseux : Flask reste optionnel)."""
    from flask import Flask, jsonify, render_template_string, request

    app = Flask(__name__)

    @app.route("/", methods=["GET", "POST"])
    def index() -> Any:
        result = ""
        error = ""
        form = request.form
        tag = form.get("tag", "#QGRJ0CY")
        lock = form.get("lock", "")
        exclude = form.get("exclude", "")
        offline = "offline" in form
        if request.method == "POST":
            try:
                if form.get("action") == "analyze":
                    result = _analyze(tag, offline)
                elif form.get("action") == "decks":
                    result = format_decks(_decks(tag, offline, _split(lock), _split(exclude)))
            except (ClashRoyaleError, ValueError) as exc:
                error = str(exc)
        return render_template_string(
            PAGE,
            result=result,
            error=error,
            tag=tag,
            lock=lock,
            exclude=exclude,
            offline=offline,
        )

    @app.get("/health")
    def health() -> Any:
        return jsonify({"ok": True})

    @app.post("/api/analyze")
    def api_analyze() -> Any:
        payload = request.get_json(silent=True) or {}
        try:
            tag = payload.get("tag", "#QGRJ0CY")
            offline = bool(payload.get("offline", False))
            profile, catalog, battles_raw = _load(tag, offline)
            kb = KB.with_catalog(catalog)
            return jsonify(
                build_diagnostic(
                    profile,
                    analyze_deck(profile.current_deck, profile, kb=kb),
                    analyze_battles(battles_raw, kb=kb),
                )
            )
        except (ClashRoyaleError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    @app.post("/api/decks")
    def api_decks() -> Any:
        payload = request.get_json(silent=True) or {}
        try:
            decks = _decks(
                payload.get("tag", "#QGRJ0CY"),
                bool(payload.get("offline", False)),
                payload.get("lock", []) or [],
                payload.get("exclude", []) or [],
                int(payload.get("count", 3)),
                payload.get("strategy"),
            )
            return jsonify([deck.to_dict() for deck in decks])
        except (ClashRoyaleError, ValueError) as exc:
            return jsonify({"error": str(exc)}), 400

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
