# YarnMatcha

## Setup bazy danych:

Baza powstaje od zera z plików `database/schema.sql`, `database/seed.sql` i `database/wloczki.xlsx`.

1. Na początek należy wykonać w terminalu polecenie, które importuje wszystko co potrzebne do uruchomienia aplikacji: `pip install -r requirements.txt`
2. Następnie należy uruchomić `python database/init_db.py`
3. Oczekiwany rezyltat w terminalu to:
   \_Import włóczek z wloczki.xlsx:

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

## Konfiguracja środowiska SWD

### 1. Przygotowanie środowiska Python

Zalecana wersja Pythona: 3.12.
powershell
py -3.12 -m venv .venv
..venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

### 2. Instalacja PySMILE

Instalacja akademickiej wersji biblioteki:
powershell
python -m pip install --index-url https://support.bayesfusion.com/pysmile-A/ pysmile
Licencję akademicką należy pobrać ze strony:
https://download.bayesfusion.com/

Plik `pysmile_license.py` należy umieścić w głównym katalogu projektu.

### 3. Przygotowanie modelu GeNIe

Plik roboczego modelu `yarn_model_newnew.xdsl` należy umieścić w katalogu `swd/models/`.

Aby uniknąć przypadkowego dodania licencji i roboczego modelu do repozytorium:
powershell
Add-Content .git/info/exclude "pysmile_license.py"
Add-Content .git/info/exclude "swd/models/yarn_model_newnew.xdsl"

### 4. Inicjalizacja bazy danych

powershell
python database/init_db.py

### 5. Sprawdzenie działania PySMILE

powershell
python -c "from swd.inference import load_model; net = load_model('swd/models/yarn_model_newnew.xdsl'); net.update_beliefs(); print(net.get_node_value('Overall'))"

### 6. Uruchomienie testów SWD

powershell
python -m pip install pytest
python -m pytest tests/test_swd.py -v
Testy integracji PySMILE wymagają lokalnej licencji oraz pliku modelu. W przypadku ich braku testy zostaną pominięte.

Aktualna integracja wykorzystuje roboczą wersję modelu GeNIe. Po otrzymaniu finalnego modelu instrukcja zostanie zaktualizowana.
