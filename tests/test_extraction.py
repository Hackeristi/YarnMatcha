import pytest

from pjn.extraction import extract_preferences


def test_extracts_core_project_preferences_in_polish():
    result = extract_preferences(
        "Chcę zrobić sweter na drutach, jestem początkująca, na zimę, na dwie nitki."
    )

    assert result["project_type"] == "sweater"
    assert result["technique"] == "knitting"
    assert result["skill_level"] == "beginner"
    assert result["season"] == "winter"
    assert result["strands"] == 2


def test_extracts_yarn_weight_quantity_sizes_and_budget():
    result = extract_preferences(
        "Potrzebuję 400 g włóczki 250 m/100 g, druty 3.5-4 mm, budżet 50-120 zł."
    )

    assert result["quantity_g"] == 400.0
    assert result["meters_per_100g"] == 250.0
    assert result["min_size"] == 3.5
    assert result["max_size"] == 4.0
    assert result["budget_min"] == 50.0
    assert result["budget_max"] == 120.0


def test_extracts_preferred_and_excluded_fibers_and_constraints():
    result = extract_preferences(
        "Wolę 100% bawełny bez moheru, jestem weganką, mam wrażliwą skórę i chcę prać w pralce."
    )

    assert result["preferred_fibers"] == ["cotton"]
    assert result["excluded_fibers"] == ["mohair"]
    assert result["only_100_percent"] is True
    assert result["vegan_only"] is True
    assert result["sensitive_skin"] is True
    assert result["machine_washable"] is True


def test_extracts_single_tool_size_and_single_maximum_budget():
    result = extract_preferences("Szydełko 5 mm i budżet do 80 zł.")

    assert result["min_size"] == 5.0
    assert result["max_size"] == 5.0
    assert result["budget_min"] == 0.0
    assert result["budget_max"] == 80.0


def test_extracts_similar_yarn_id_and_all_seasons():
    result = extract_preferences("Szukam zamiennika włóczki nr 42 na cały rok.")

    assert result["similar_yarn_id"] == 42
    assert result["season"] == "all_seasons"


def test_returns_contract_defaults_for_unmentioned_preferences():
    result = extract_preferences("Chcę zrobić sweter.")

    assert set(result) == {
        "project_type",
        "technique",
        "skill_level",
        "season",
        "strands",
        "meters_per_100g",
        "quantity_g",
        "min_size",
        "max_size",
        "custom_tool_size",
        "budget_min",
        "budget_max",
        "preferred_fibers",
        "excluded_fibers",
        "only_100_percent",
        "vegan_only",
        "machine_washable",
        "sensitive_skin",
        "similar_yarn_id",
    }
    assert result["project_type"] == "sweater"
    assert result["technique"] is None
    assert result["skill_level"] is None
    assert result["season"] is None
    assert result["strands"] is None
    assert result["min_size"] is None
    assert result["max_size"] is None
    assert result["custom_tool_size"] is False
    assert result["budget_min"] == 0.0
    assert result["budget_max"] is None
    assert result["preferred_fibers"] == []
    assert result["excluded_fibers"] == []
    assert result["only_100_percent"] is False
    assert result["vegan_only"] is False
    assert result["machine_washable"] is False
    assert result["sensitive_skin"] is False
    assert result["similar_yarn_id"] is None


def test_does_not_turn_negated_preferences_into_requirements():
    result = extract_preferences(
        "Nie jestem weganką, nie mam wrażliwej skóry i nie chcę prać w pralce. "
        "Nie zależy mi na 100% bawełny."
    )

    assert result["vegan_only"] is False
    assert result["sensitive_skin"] is False
    assert result["machine_washable"] is False
    assert result["only_100_percent"] is False


def test_extracts_minimum_budget_without_maximum():
    result = extract_preferences("Mogę wydać co najmniej 40 zł.")

    assert result["budget_min"] == 40.0
    assert result["budget_max"] is None


def test_extracts_custom_tool_size_preference():
    result = extract_preferences(
        "Chcę ręcznie zmienić rozmiar narzędzia na 4 mm."
    )

    assert result["custom_tool_size"] is True
    assert result["min_size"] == 4.0
    assert result["max_size"] == 4.0


def test_rejects_non_string_input():
    with pytest.raises(TypeError):
        extract_preferences(None)
