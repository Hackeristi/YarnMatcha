from swd.explanations import generate_explanations


def test_generate_explanations_returns_empty_list_without_matching_conditions():
    result = generate_explanations({}, {})

    assert result == []


def test_generate_explanations_includes_weight_and_price_matches():
    result = generate_explanations(
        {"WeightFit": "match", "PriceFit": "within"},
        {},
    )

    assert result == [
        "Suitable yarn weight for this project.",
        "Within budget.",
    ]


def test_generate_explanations_accepts_current_price_node_name():
    result = generate_explanations({"PriceVsBudget": "within"}, {})

    assert result == ["Within budget."]


def test_generate_explanations_falls_back_to_current_price_node_name():
    result = generate_explanations(
        {"PriceFit": None, "PriceVsBudget": "within"},
        {},
    )

    assert result == ["Within budget."]


def test_generate_explanations_accepts_legacy_pilling_node_name():
    result = generate_explanations({}, {"Pilling": {"high": 0.41}})

    assert result == ["May be prone to pilling."]


def test_generate_explanations_uses_strict_probability_thresholds():
    result = generate_explanations(
        {"SensitiveSkin": "yes"},
        {
            "PillingRisk": {"high": 0.4},
            "Itch": {"high": 0.3},
            "SeasonFit": {"poor": 0.4},
        },
    )

    assert result == []


def test_generate_explanations_includes_probability_warnings_above_thresholds():
    result = generate_explanations(
        {"SensitiveSkin": "yes"},
        {
            "PillingRisk": {"high": 0.41},
            "Itch": {"high": 0.31},
            "SeasonFit": {"poor": 0.41},
        },
    )

    assert result == [
        "May be prone to pilling.",
        "May feel itchy on sensitive skin.",
        "May be less suitable for the selected season.",
    ]


def test_generate_explanations_does_not_add_itch_warning_for_insensitive_skin():
    result = generate_explanations(
        {"SensitiveSkin": "no"},
        {"Itch": {"high": 0.8}},
    )

    assert result == []


def test_generate_explanations_accepts_boolean_sensitive_skin_evidence():
    result = generate_explanations(
        {"SensitiveSkin": True},
        {"Itch": {"high": 0.31}},
    )

    assert result == ["May feel itchy on sensitive skin."]
