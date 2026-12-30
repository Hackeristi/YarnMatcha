from collections.abc import Mapping


def _probability(
    probabilities: Mapping[str, object],
    nodes: tuple[str, ...],
    state: str,
) -> float | None:
    for node in nodes:
        distribution = probabilities.get(node)
        if isinstance(distribution, Mapping):
            value = distribution.get(state)
            if isinstance(value, (int, float)):
                return float(value)
    return None


def _is_yes(value: object) -> bool:
    return value is True or (
        isinstance(value, str) and value.lower() in {"yes", "true"}
    )


def generate_explanations(
    evidence: Mapping[str, object],
    probabilities: Mapping[str, object],
) -> list[str]:
    explanations = []

    if evidence.get("WeightFit") == "match":
        explanations.append("Suitable yarn weight for this project.")

    price_fit = evidence.get("PriceFit")
    if price_fit is None:
        price_fit = evidence.get("PriceVsBudget")
    if price_fit == "within":
        explanations.append("Within budget.")

    pilling_probability = _probability(
        probabilities,
        ("Pilling", "PillingRisk"),
        "high",
    )
    if pilling_probability is not None and pilling_probability > 0.4:
        explanations.append("May be prone to pilling.")

    itch_probability = _probability(probabilities, ("Itch",), "high")
    if (
        _is_yes(evidence.get("SensitiveSkin"))
        and itch_probability is not None
        and itch_probability > 0.3
    ):
        explanations.append("May feel itchy on sensitive skin.")

    season_probability = _probability(probabilities, ("SeasonFit",), "poor")
    if season_probability is not None and season_probability > 0.4:
        explanations.append("May be less suitable for the selected season.")

    return explanations
