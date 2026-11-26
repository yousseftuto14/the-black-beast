from src.api import sample_data
from src.models.schemas import (
    Battle,
    OwnedCard,
    PlayerProfile,
    parse_battlelog,
    parse_catalog,
    to_key,
)


def test_to_key():
    assert to_key("Hog Rider") == "hog_rider"
    assert to_key("X-Bow") == "x_bow"
    assert to_key("The Log") == "the_log"


def test_owned_card():
    card = OwnedCard.from_dict(
        {"id": 1, "name": "Hog Rider", "level": 12, "maxLevel": 15, "evolutionLevel": 1}
    )
    assert card.key == "hog_rider" and card.is_evolved
    assert card.to_dict()["maxLevel"] == 15


def test_player_profile():
    profile = PlayerProfile.from_dict(sample_data.player())
    assert profile.tag == "#QGRJ0CY"
    assert profile.king_tower_level == 16
    assert profile.trophies == 14000
    assert len(profile.current_deck) == 8
    assert "hog_rider" in profile.owned_by_key()


def test_catalog_and_battlelog():
    catalog = parse_catalog(sample_data.catalog())
    assert "hog_rider" in catalog and catalog["hog_rider"]["name"] == "Hog Rider"

    battles = parse_battlelog(sample_data.battlelog())
    assert battles and isinstance(battles[0], Battle)
    assert battles[0].result in {"win", "loss", "draw"}
    assert battles[0].team_cards


def test_battle_handles_empty_payload():
    battle = Battle.from_dict({})
    assert battle.result in {"win", "loss", "draw"} and battle.team_cards == []
