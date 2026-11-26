import pytest

from src.api import sample_data
from src.builder import DeckGenerator
from src.builder.knowledge_base import KB
from src.models.schemas import OwnedCard, PlayerProfile, parse_catalog


def fixture_generator():
    profile = PlayerProfile.from_dict(sample_data.player())
    return DeckGenerator(profile.cards, parse_catalog(sample_data.catalog())), profile


def test_generate_constraints():
    generator, profile = fixture_generator()
    owned = set(profile.owned_by_key())
    decks = generator.generate(locked=["hog_rider"], excluded=["sparky", "golem"], count=3)

    assert len(decks) == 3
    for deck in decks:
        keys = deck.keys()
        assert len(keys) == 8
        assert len(set(keys)) == 8
        assert set(keys) <= owned
        assert "hog_rider" in keys
        assert "sparky" not in keys and "golem" not in keys
        assert 1 <= sum(1 for key in keys if KB.is_win_condition(key)) <= 2
        assert sum(1 for key in keys if KB.is_spell(key)) >= 1
        assert any(KB.has_air_defense(key) for key in keys)
        assert 0 <= deck.score <= 100
        assert deck.plan and deck.synergies and deck.weaknesses


def test_decks_are_distinct():
    generator, _ = fixture_generator()
    decks = generator.generate(count=5)
    signatures = [frozenset(deck.keys()) for deck in decks]
    assert len(set(signatures)) == len(signatures) == 5


def test_locked_card_not_owned_warns():
    generator, _ = fixture_generator()
    decks = generator.generate(locked=["carte_inexistante"], count=1)
    assert any("non possédée" in warning for warning in decks[0].warnings)


def test_display_name_is_accepted():
    generator, _ = fixture_generator()
    decks = generator.generate(locked=["Hog Rider"], count=1)
    assert "hog_rider" in decks[0].keys()


def test_too_few_cards():
    generator = DeckGenerator(
        [OwnedCard.from_dict({"id": i, "name": f"Card {i}", "level": 5}) for i in range(3)]
    )
    with pytest.raises(ValueError, match="8 cartes"):
        generator.generate()


def test_strategy_is_used():
    generator, _ = fixture_generator()
    decks = generator.generate(strategy="cycle", count=1)
    assert decks[0].archetype == "cycle"
