# YarnMatcha

## Setup bazy danych:
Baza powstaje od zera z plików `database/schema.sql`, `database/seed.sql` i `database/wloczki.xlsx`.
1. Na początek należy wykonać w terminalu polecenie, które importuje wszystko co potrzebne do uruchomienia aplikacji: `pip install -r requirements.txt`
2. Następnie należy uruchomić `python database/init_db.py`
3. Oczekiwany rezyltat w terminalu to:
_Import włóczek z wloczki.xlsx:

```text
Liczba wierszy w tabelach:
  composition: 150
  fiber: 14
  project_type: 7
  season: 4
  season_fiber: 34
  skill_level: 3
  technique: 2
  technique_weight: 16
  yarn: 83
  yarn_weight: 8

Gotowe: yarn.db (dodane włóczki: 83, pominięte: 0)
```
Jeśli któryś wiersz z Excela ma błąd, skrypt go pominie i wypisze powód, np.:

```text
  Wiersz 86 (Nazwa włóczki): pominięty – skład sumuje się do 90%, a powinien do 100%
```
Plik `database/yarn.db` nie jest w repozytorium. Każdy tworzy go u siebie
tym poleceniem, a wszystkie zmiany wprowadza się w plikach źródłowych, nie w bazie.