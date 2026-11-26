import json

import pytest

from src.cli import main


def test_config(capsys):
    assert main(["config"]) == 0
    assert "Configuration" in capsys.readouterr().out


def test_analyze_offline(capsys):
    assert main(["--offline", "analyze", "#QGRJ0CY"]) == 0
    assert "ANALYSE DU COMPTE" in capsys.readouterr().out


def test_analyze_json_offline(capsys):
    assert main(["analyze", "#QGRJ0CY", "--offline", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["player"]["tag"] == "#QGRJ0CY"
    assert "deckAudit" in payload and "battleAnalysis" in payload


def test_decks_offline(capsys):
    assert main(
        ["--offline", "decks", "#QGRJ0CY", "--lock", "hog_rider", "--exclude", "sparky", "--json"]
    ) == 0
    decks = json.loads(capsys.readouterr().out)
    assert len(decks) == 3
    assert all("hog_rider" in [c["key"] for c in deck["cards"]] for deck in decks)


def test_invalid_tag(capsys):
    assert main(["--offline", "analyze", "bad-tag!"]) == 1
    assert "Erreur" in capsys.readouterr().err


def test_web_app_creation():
    pytest.importorskip("flask")
    from src.web.app import create_app

    app = create_app()
    assert app.test_client().get("/health").get_json() == {"ok": True}
