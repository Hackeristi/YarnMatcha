# Kontrakt ekstraktora PJN

## Funkcja

```python
extract_preferences(text: str) -> dict[str, object]
```

Funkcja przyjmuje opis projektu napisany przez użytkownika i zwraca słownik preferencji zgodny z wejściem `rank_yarns(preferences)`.

## Pola wyniku

| Pole | Typ | Wartości lub wartość domyślna |
|---|---|---|
| `project_type` | `str \| None` | Kanoniczna nazwa typu projektu po angielsku |
| `technique` | `str \| None` | `knitting` lub `crochet` |
| `skill_level` | `str \| None` | `beginner`, `intermediate` lub `advanced` |
| `season` | `str \| None` | `spring`, `summer`, `autumn`, `winter` lub `all_seasons` |
| `strands` | `int \| None` | Liczba nitek 1–4 |
| `meters_per_100g` | `float \| None` | Docelowy metraż na 100 g |
| `quantity_g` | `float \| None` | Potrzebna liczba gramów na jedną nitkę |
| `min_size` | `float \| None` | Minimalny rozmiar narzędzia w mm |
| `max_size` | `float \| None` | Maksymalny rozmiar narzędzia w mm |
| `custom_tool_size` | `bool` | `False`, jeśli opis nie wskazuje ręcznej zmiany rozmiaru |
| `budget_min` | `float` | `0.0`, jeśli opis nie podaje minimum |
| `budget_max` | `float \| None` | `None`, jeśli opis nie podaje maksimum |
| `preferred_fibers` | `list[str]` | Pusta lista, jeśli brak preferencji |
| `excluded_fibers` | `list[str]` | Pusta lista, jeśli brak wykluczeń |
| `only_100_percent` | `bool` | `False`, jeśli opis nie wymaga 100% preferowanego surowca |
| `vegan_only` | `bool` | `False`, jeśli opis tego nie wymaga |
| `machine_washable` | `bool` | `False`, jeśli opis tego nie wymaga |
| `sensitive_skin` | `bool` | `False`, jeśli opis nie wskazuje wrażliwej skóry |
| `similar_yarn_id` | `int \| None` | `None`, jeśli opis nie wskazuje ID zamiennika |

Nazwy typów projektów, technik, poziomów, sezonów i surowców są zwracane w postaci kanonicznych wartości angielskich używanych przez kontrakt SWD. Brak wykrytej wartości tekstowej lub liczbowej jest zwracany jako `None`.

## Przykład

Opis `Chcę zrobić sweter na drutach na zimę, na dwie nitki.` zwraca między innymi:

```python
{
    "project_type": "sweater",
    "technique": "knitting",
    "season": "winter",
    "strands": 2,
}
```

Pozostałe pola są obecne w słowniku i przyjmują ustalone wartości domyślne.

## Zakres wariantu v1

Ekstrakcja korzysta z reguł, wyrażeń regularnych i słowników polskich oraz angielskich aliasów. Zaprzeczenia przy preferencjach dotyczących surowców, weganizmu, skóry, prania i 100% składu są uwzględniane przez reguły. Kontrakt wymaga potwierdzenia przez moduł PJN Kariny przed integracją.
