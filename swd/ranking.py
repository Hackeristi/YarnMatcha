import math
from pathlib import Path
from database import queries
from swd import inference

MODEL_PATH = Path(__file__).resolve().parent / "models" / "yarn_model_newnew.xdsl"

def matches_preferred_fibers(yarn, preferred_fibers):
    if not preferred_fibers:
        return True

    for fiber in yarn["composition"]:
        if fiber["name"] in preferred_fibers:
            return True

    return False

def matches_pure_fiber(yarn, preferred_fibers, only_100_percent):
    if not only_100_percent:
        return True

    for fiber in yarn["composition"]:
        if fiber["name"] in preferred_fibers and fiber["percentage"] == 100:
            return True

    return False

def no_excluded_fibers(yarn, excluded_fibers):
    for fiber in yarn["composition"]:
        if fiber["name"] in excluded_fibers:
            return False

    return True

def matches_vegan(yarn, vegan_only):
    if not vegan_only:
        return True

    for fiber in yarn["composition"]:
        if not fiber["vegan"]:
            return False

    return True

def matches_machine_wash(yarn, machine_washable):
    if not machine_washable:
        return True

    return bool(yarn["machine_wash"])

def matches_sensitive_skin(yarn, sensitive_skin):
    if not sensitive_skin:
        return True

    if yarn["structure"] == "fluffy":
        return False

    for fiber in yarn["composition"]:
        if fiber["name"] in ["wool", "mohair"]:
            return False

    return True

def calculate_cost(yarn, quantity_g):
    skeins_needed = math.ceil(quantity_g / yarn["weight_g"])
    total_price = round(skeins_needed * yarn["price_per_skein"], 2)

    return skeins_needed, total_price

def matches_budget(total_price, budget_max):
    return total_price <= round(budget_max * 1.2, 2)

def filter_yarns(preferences):
    yarns = queries.get_yarns_with_composition()
    filtered_yarns = []

    for yarn in yarns:
        if not matches_preferred_fibers(yarn, preferences["preferred_fibers"]):
            continue

        if not matches_pure_fiber(yarn, preferences["preferred_fibers"], preferences["only_100_percent"]):
            continue

        if not no_excluded_fibers(yarn, preferences["excluded_fibers"]):
            continue

        if not matches_vegan(yarn, preferences["vegan_only"]):
            continue

        if not matches_machine_wash(yarn, preferences["machine_washable"]):
            continue

        if not matches_sensitive_skin(yarn, preferences["sensitive_skin"]):
            continue

        skeins_needed, total_price = calculate_cost(yarn, preferences["quantity_g"])

        if not matches_budget(total_price, preferences["budget_max"]):
            continue

        yarn["skeins_needed"] = skeins_needed
        yarn["total_price"] = total_price

        filtered_yarns.append(yarn)

    return filtered_yarns

def get_weight_category(meters_per_100g):
    weights = queries.get_yarn_weights()

    for weight in weights:
        if meters_per_100g >= weight["meters_from"]:
            if weight["meters_to"] is None or meters_per_100g < weight["meters_to"]:
                return weight

    return None

def get_recommended_tool_size(weight_id, technique):
    tool_sizes = queries.get_tool_sizes()

    for tool in tool_sizes:
        if tool["id_weight"] == weight_id and tool["technique"] == technique:
            return tool["mm_from"], tool["mm_to"]

    return None, None

def calculate_weight_fit(yarn_weight_id, target_weight_id):
    difference = abs(yarn_weight_id - target_weight_id)

    if difference == 0:
        return "match"

    if difference == 1:
        return "close"

    return "far"

def calculate_price_fit(total_price, budget_min, budget_max):
    if total_price < budget_min:
        return "below_min"

    if total_price <= budget_max:
        return "within"

    return "slightly_above"

def calculate_fiber_preference_fit(yarn, preferred_fibers):
    if not preferred_fibers:
        return "full"

    percentage = 0

    for fiber in yarn["composition"]:
        if fiber["name"] in preferred_fibers:
            percentage += fiber["percentage"]

    if percentage == 100:
        return "full"

    if percentage > 0:
        return "partial"

    return "none"

def calculate_synthetic_share(yarn):
    percentage = 0

    for fiber in yarn["composition"]:
        if fiber["name"] in ["acrylic", "polyester", "nylon"]:
            percentage += fiber["percentage"]

    if percentage == 0:
        return "none"

    if percentage <= 30:
        return "up_to_30"

    return "over_30"

def calculate_fiber_group(yarn):
    fiber_groups = {
        "wool": "wool",
        "merino wool": "fine_animal",
        "cashmere": "fine_animal",
        "silk": "fine_animal",
        "yak": "fine_animal",
        "alpaca": "alpaca",
        "mohair": "mohair",
        "cotton": "plant",
        "linen": "plant",
        "viscose": "plant",
        "bamboo": "plant",
        "acrylic": "synthetic",
        "polyester": "synthetic",
        "nylon": "synthetic"
    }

    percentages = {}

    for fiber in yarn["composition"]:
        group = fiber_groups[fiber["name"]]
        percentages[group] = percentages.get(group, 0) + fiber["percentage"]

    return max(percentages, key=percentages.get)

def calculate_season_fiber_match(yarn, season):
    if season == "all_seasons":
        return "full"

    season_fibers = queries.get_season_fibers()
    suitable_fibers = []

    for fiber in season_fibers:
        if fiber["season"] == season:
            suitable_fibers.append(fiber["fiber"])

    percentage = 0

    for fiber in yarn["composition"]:
        if fiber["name"] in suitable_fibers:
            percentage += fiber["percentage"]

    if percentage == 100:
        return "full"

    if percentage > 0:
        return "partial"

    return "none"

def build_evidence(yarn, preferences):
    target_weight = get_weight_category(preferences["meters_per_100g"])

    evidence = {
        "ProjectType": preferences["project_type"],
        "SkillLevel": preferences["skill_level"],
        "Technique": preferences["technique"],
        "Season": preferences["season"],
        "SensitiveSkin": "yes" if preferences["sensitive_skin"] else "no",
        "Structure": yarn["structure"],
        "FiberGroup": calculate_fiber_group(yarn),
        "SyntheticShare": calculate_synthetic_share(yarn),
        "SeasonFiberMatch": calculate_season_fiber_match(yarn, preferences["season"]),
        "WeightFit": calculate_weight_fit(yarn["id_yarn_weight"], target_weight["id"]),
        "PriceVsBudget": calculate_price_fit(yarn["total_price"], preferences["budget_min"], preferences["budget_max"]),
        "FiberPreferenceMatch": calculate_fiber_preference_fit(yarn, preferences["preferred_fibers"])
    }

    return evidence

def validate_preferences(preferences):
    if preferences["budget_min"] <= 0:
        raise ValueError("Minimum budget must be greater than zero.")

    if preferences["budget_max"] <= preferences["budget_min"]:
        raise ValueError("Maximum budget must be greater than minimum budget.")

    if preferences["meters_per_100g"] <= 0:
        raise ValueError("Meters per 100 g must be greater than zero.")

    if preferences["quantity_g"] <= 0:
        raise ValueError("Yarn quantity must be greater than zero.")

    if preferences["only_100_percent"] and not preferences["preferred_fibers"]:
        raise ValueError("Select at least one preferred fiber.")

def sort_results(results):
    return sorted(results, key=lambda yarn: (-yarn["score"], yarn["total_price"]))[:5]

def prepare_result(yarn, score, preferences):
    min_size, max_size = get_recommended_tool_size(
        yarn["id_yarn_weight"], preferences["technique"]
    )

    return {
        "yarn_id": yarn["id"],
        "name": yarn["name"],
        "brand": yarn["brand"],
        "score": score,
        "composition": {
            fiber["name"]: fiber["percentage"]
            for fiber in yarn["composition"]
        },
        "weight_g": yarn["weight_g"],
        "yardage_m": yarn["yardage_m"],
        "price_per_skein": yarn["price_per_skein"],
        "skeins_needed": yarn["skeins_needed"],
        "total_price": yarn["total_price"],
        "recommended_min_size": min_size,
        "recommended_max_size": max_size,
        "machine_wash": bool(yarn["machine_wash"]),
        "link": yarn["link"],
        "reasons": []
    }

def rank_yarns(preferences):
    validate_preferences(preferences)

    yarns = filter_yarns(preferences)

    if not yarns:
        return []

    network = inference.load_model(MODEL_PATH)
    results = []

    for yarn in yarns:
        evidence = build_evidence(yarn, preferences)
        score = inference.evaluate_yarn(network, evidence)
        result = prepare_result(yarn, score, preferences)
        results.append(result)

    return sort_results(results)