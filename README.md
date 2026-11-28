# kzp-labv25-chyvantukh-python

Окремий репозиторій для Python-робіт курсу «Кросплатформні засоби програмування».

Java-роботи зберігаються в репозиторії
[kzp-labv25-chyvantukh](https://github.com/Chyvantukh/kzp-labv25-chyvantukh).

Зміни реалізуються в окремих гілках від захищеної `main` і надходять через Pull Request.

## Розробка

Потрібен Python 3.11 або новіший. Створіть віртуальне середовище та встановіть
проєкт разом із залежностями розробки:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Код пакунка розміщується в `src/kzp_lab06/`, а тести — у `tests/`.

Перевірки, які також запускаються в CI на Ubuntu, Windows і macOS:

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```
