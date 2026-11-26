from src.analysis import analyze_battles, analyze_deck
from src.api import sample_data
from src.models.schemas import PlayerProfile, parse_battlelog


def profile():
    return PlayerProfile.from_dict(sample_data.player())


def test_deck_audit():
    player = profile()
    report = analyze_deck(player.current_deck, player)
    assert 0 <= report.score <= 100
    assert report.grade in {"A", "B", "C", "D", "E"}
    assert report.win_conditions == ["Fût à gobelins"]
    assert "Flèches" in report.spells
    assert report.avg_elixir > 0
    assert report.cost_curve
    serialized = report.to_dict()
    assert "avgElixir" in serialized and "recommendations" in serialized


def test_deck_audit_respects_king_level():
    player = profile()
    report = analyze_deck(player.current_deck, player)
    # Un roi niveau 16 avec des cartes niveau 16 : aucune carte sous-évoluée.
    assert all(item["name"] != "Hog Rider" for item in report.underleveled)


def test_empty_deck():
    report = analyze_deck([])
    assert report.score == 0
    assert report.weaknesses


def test_battle_analysis():
    report = analyze_battles(parse_battlelog(sample_data.battlelog()))
    assert report.total == 30
    assert report.wins + report.losses + report.draws == report.total
    assert 0 <= report.winrate <= 100
    assert len(report.recent_form) == 5
    assert report.problematic_matchups
    assert report.opponent_win_conditions[0]["name"]


def test_empty_battlelog():
    report = analyze_battles([])
    assert report.total == 0
    assert report.recommendations
    assert report.to_dict()["winrate"] == 0.0
