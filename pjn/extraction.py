import re
import unicodedata


_PROJECT_TYPES = {
    "sweater": ("sweater", "jumper", "sweter", "swetra"),
    "blouse": ("blouse", "bluzka", "bluzki"),
    "top": ("top",),
    "socks": ("socks", "sock", "skarpetki", "skarpetek", "skarpety"),
    "hat": ("hat", "beanie", "czapka", "czapki"),
    "scarf": ("scarf", "szalik", "szal", "szala"),
    "gloves": ("gloves", "mittens", "rekawiczki", "rekawiczek"),
    "cardigan": ("cardigan", "kardigan", "kardiganu"),
    "skirt": ("skirt", "spodnica", "spodnice"),
    "dress": ("dress", "sukienka", "sukienki"),
    "blanket": ("blanket", "koc", "koca"),
    "shawl": ("shawl", "chusta", "chusty"),
    "bag": ("bag", "torba", "torby"),
    "poncho": ("poncho", "ponczo"),
    "vest": ("vest", "kamizelka", "kamizelki"),
    "headband": ("headband", "opaska", "opaski"),
    "shorts": ("shorts", "szorty"),
    "slippers": ("slippers", "kapcie", "kapci"),
    "leg_warmers": ("leg warmers", "ocieplacze na nogi"),
    "cushion_cover": ("cushion cover", "poszewka na poduszke"),
    "table_runner": ("table runner", "bieznik na stol"),
    "beach_cover_up": ("beach cover up", "narzutka plazowa"),
}

_TECHNIQUES = {
    "knitting": (
        "knitting",
        "knit",
        "na drutach",
        "drutami",
        "robienie na drutach",
        "dzierganie na drutach",
    ),
    "crochet": (
        "crochet",
        "crocheting",
        "na szydelku",
        "szydelkiem",
        "robienie na szydelku",
        "dzierganie na szydelku",
    ),
}

_SKILL_LEVELS = {
    "beginner": (
        "beginner",
        "beginners",
        "poczatkujacy",
        "poczatkujaca",
        "poczatkujace",
        "poczatkujacych",
    ),
    "intermediate": (
        "intermediate",
        "sredniozaawansowany",
        "sredniozaawansowana",
        "sredniozaawansowane",
    ),
    "advanced": (
        "advanced",
        "zaawansowany",
        "zaawansowana",
        "zaawansowane",
    ),
}

_SEASONS = {
    "spring": ("spring", "wiosna", "wiosne", "wiosenny", "wiosenna"),
    "summer": ("summer", "lato", "letni", "letnia"),
    "autumn": ("autumn", "fall", "jesien", "jesienny", "jesienna"),
    "winter": ("winter", "zima", "zime", "zimowy", "zimowa"),
    "all_seasons": (
        "all seasons",
        "all season",
        "caly rok",
        "cala pora roku",
        "kazda pore roku",
        "caloroczny",
        "caloroczna",
    ),
}

_FIBERS = {
    "merino wool": ("merino wool", "merino", "welna merino", "merynos"),
    "wool": ("wool", "welna", "welny", "welne", "welnie"),
    "alpaca": ("alpaca", "alpaka", "alpaki"),
    "mohair": ("mohair", "moher", "mohairu", "moheru"),
    "silk": ("silk", "jedwab", "jedwabiu", "jedwabna"),
    "cashmere": ("cashmere", "kaszmir", "kaszmiru"),
    "cotton": ("cotton", "bawelna", "bawelny", "bawelne", "bawelnie"),
    "linen": ("linen", "len", "lnu", "lniana"),
    "viscose": ("viscose", "wiskoza", "wiskozy"),
    "bamboo": ("bamboo", "bambus", "bambusowa"),
    "acrylic": ("acrylic", "akryl", "akrylowa"),
    "polyester": ("polyester", "poliester", "poliestrowa"),
    "nylon": ("nylon", "poliamid"),
    "yak": ("yak", "jak", "jaka"),
}

_EXCLUSION_PREFIX = re.compile(
    r"(?:\bbez\b|\bnie chce\b|\bnie lubie\b|\bwykluczam\b|\bunikam\b)[^,;.!?]*$"
)
_NEGATION_PREFIX = re.compile(r"\b(?:nie|not|never)\b(?:\s+\w+){0,4}\s*$")
_NUMBER = r"\d+(?:[.,]\d+)?"


def _normalize(text):
    translation = str.maketrans(
        {"ł": "l", "Ł": "L", "€": " eur ", "–": "-", "—": "-"}
    )
    normalized = unicodedata.normalize("NFKD", text.translate(translation))
    return normalized.encode("ascii", "ignore").decode("ascii").lower()


def _alias_matches(text, aliases):
    matches = []
    ordered_aliases = sorted(aliases, key=len, reverse=True)
    occupied = []

    for alias in ordered_aliases:
        pattern = re.compile(rf"(?<!\w){re.escape(alias)}(?!\w)")
        for match in pattern.finditer(text):
            if any(match.start() < end and start < match.end() for start, end in occupied):
                continue
            matches.append((match.start(), match.end(), alias))
            occupied.append((match.start(), match.end()))

    return sorted(matches)


def _first_canonical(text, choices):
    matches = []
    for canonical, aliases in choices.items():
        for start, end, alias in _alias_matches(text, aliases):
            matches.append((start, -(end - start), canonical))
    if not matches:
        return None
    return min(matches)[2]


def _number(value):
    return float(value.replace(",", "."))


def _is_negated(text, start):
    prefix = text[max(0, start - 64) : start]
    return bool(_NEGATION_PREFIX.search(prefix))


def _has_positive_match(text, pattern):
    return any(
        not _is_negated(text, match.start())
        for match in re.finditer(pattern, text)
    )


def _parse_strands(text):
    number_words = {
        "jedna": 1,
        "jednej": 1,
        "jedno": 1,
        "dwie": 2,
        "dwoch": 2,
        "trzy": 3,
        "cztery": 4,
    }
    match = re.search(
        r"(?<!\w)([1-4]|jedna|jednej|jedno|dwie|dwoch|trzy|cztery)\s*(?:nitk\w*|strands?)\b",
        text,
    )
    if match:
        token = match.group(1)
        return int(token) if token.isdigit() else number_words[token]
    if re.search(r"\b(single strand|pojedyncza nitka|jedna nitka)\b", text):
        return 1
    return None


def _parse_yarn_weight(text):
    patterns = (
        re.compile(
            rf"(?P<meters>{_NUMBER})\s*(?:m|metrow|metry)\s*(?:/|na)\s*100\s*(?:g|gramow|gramy)\b"
        ),
        re.compile(
            rf"100\s*(?:g|gramow|gramy)\s*(?:=|to|ma)\s*(?P<meters>{_NUMBER})\s*(?:m|metrow|metry)\b"
        ),
    )
    for pattern in patterns:
        match = pattern.search(text)
        if match:
            return _number(match.group("meters")), match.span()
    return None, None


def _parse_quantity(text, yarn_weight_span):
    quantity_text = text
    if yarn_weight_span:
        quantity_text = text[: yarn_weight_span[0]] + " " + text[yarn_weight_span[1] :]
    match = re.search(
        rf"(?<!\w)({_NUMBER})\s*(?:g|gram|gramy|gramow)\b",
        quantity_text,
    )
    return _number(match.group(1)) if match else None


def _parse_tool_size(text):
    range_match = re.search(
        rf"({_NUMBER})\s*(?:-|do)\s*({_NUMBER})\s*mm\b",
        text,
    )
    if range_match:
        first = _number(range_match.group(1))
        second = _number(range_match.group(2))
        return min(first, second), max(first, second)
    single_match = re.search(rf"({_NUMBER})\s*mm\b", text)
    if single_match:
        size = _number(single_match.group(1))
        return size, size
    return None, None


def _parse_budget(text):
    range_match = re.search(
        rf"(?:\bbudzet\b\s*)?(?:\bod\b\s*)?({_NUMBER})\s*(?:-|do)\s*({_NUMBER})\s*(?:zl|pln|eur)(?!\w)",
        text,
    )
    if range_match:
        first = _number(range_match.group(1))
        second = _number(range_match.group(2))
        return min(first, second), max(first, second)

    matches = list(
        re.finditer(
            rf"(?<!\w)({_NUMBER})\s*(?:zl|pln|eur)(?!\w)",
            text,
        )
    )
    amounts = [_number(match.group(1)) for match in matches]
    if len(amounts) >= 2:
        return min(amounts), max(amounts)
    if not matches:
        return 0.0, None
    prefix = text[max(0, matches[0].start() - 24) : matches[0].start()]
    if re.search(r"\b(minimum|minimalnie|co najmniej|od)\b", prefix):
        return amounts[0], None
    return 0.0, amounts[0]


def _parse_fibers(text):
    aliases = {
        alias: canonical
        for canonical, values in _FIBERS.items()
        for alias in values
    }
    matches = []
    for alias, canonical in aliases.items():
        pattern = re.compile(rf"(?<!\w){re.escape(alias)}(?!\w)")
        for match in pattern.finditer(text):
            matches.append((match.start(), match.end(), alias, canonical))
    matches.sort(key=lambda item: (item[0], -(item[1] - item[0])))

    preferred = []
    excluded = []
    occupied = []
    for start, end, alias, canonical in matches:
        if any(start < used_end and used_start < end for used_start, used_end in occupied):
            continue
        occupied.append((start, end))
        prefix = text[max(0, start - 32) : start]
        target = excluded if _EXCLUSION_PREFIX.search(prefix) else preferred
        if canonical not in target:
            target.append(canonical)

    return preferred, excluded


def extract_preferences(text: str) -> dict[str, object]:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    normalized = _normalize(text)
    meters_per_100g, yarn_weight_span = _parse_yarn_weight(normalized)
    min_size, max_size = _parse_tool_size(normalized)
    budget_min, budget_max = _parse_budget(normalized)
    preferred_fibers, excluded_fibers = _parse_fibers(normalized)

    similar_match = re.search(
        r"\b(?:zamiennik(?:a)?\s+(?:wloczk[ai]\s+)?nr|podobna do|podobny do|wloczk[ai]\s+nr|yarn id|id wloczki)\s*#?\s*(\d+)\b",
        normalized,
    )

    return {
        "project_type": _first_canonical(normalized, _PROJECT_TYPES),
        "technique": _first_canonical(normalized, _TECHNIQUES),
        "skill_level": _first_canonical(normalized, _SKILL_LEVELS),
        "season": _first_canonical(normalized, _SEASONS),
        "strands": _parse_strands(normalized),
        "meters_per_100g": meters_per_100g,
        "quantity_g": _parse_quantity(normalized, yarn_weight_span),
        "min_size": min_size,
        "max_size": max_size,
        "custom_tool_size": bool(
            re.search(
                r"\b(?:custom tool size|niestandardowy rozmiar|recznie zmien\w* rozmiar|zmieniam rozmiar narzedzia)\b",
                normalized,
            )
        ),
        "budget_min": budget_min,
        "budget_max": budget_max,
        "preferred_fibers": preferred_fibers,
        "excluded_fibers": excluded_fibers,
        "only_100_percent": bool(
            preferred_fibers
            and _has_positive_match(normalized, r"\b100\s*%")
        ),
        "vegan_only": _has_positive_match(
            normalized,
            r"\b(?:vegan|weganski|weganska|weganskie|weganka|wegani|tylko roslinne)\b",
        ),
        "machine_washable": _has_positive_match(
            normalized,
            r"\b(?:machine washable|pra(?:c|ć) w pralce|prani[ae] w pralce|mozna prac w pralce)\b",
        ),
        "sensitive_skin": _has_positive_match(
            normalized,
            r"\b(?:sensitive skin|wrazliw\w* skor\w*)\b",
        ),
        "similar_yarn_id": int(similar_match.group(1)) if similar_match else None,
    }
