import math

from database.queries import get_yarns_with_composition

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
    yarns = get_yarns_with_composition()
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