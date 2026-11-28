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

Текстовий звіт можна сформувати програмно та зберегти у вказаний файл:

```python
from pathlib import Path

from kzp_lab06.loader import load_records
from kzp_lab06.reporting import generate_report

records = load_records(Path("data/input.csv"))
generate_report(records, Path("reports/bakery_report.txt"))
```

Запуск з командного рядка з явним вибором вхідного CSV та вихідного звіту:

```powershell
python -m kzp_lab06 --input data/input.csv --output reports/bakery_report.txt
```

Щоб встановити або оновити команду `kzp-lab06`, виконай:

```powershell
python -m pip install -e ".[dev]"
```

Після цього CLI також доступний як команда:

```powershell
kzp-lab06 --input data/input.csv --output reports/bakery_report.txt
```

Перевірки, які також запускаються в CI на Ubuntu, Windows і macOS:

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```
