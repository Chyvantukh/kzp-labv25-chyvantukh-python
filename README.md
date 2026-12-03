# kzp-labv25-chyvantukh-python

Окремий репозиторій для Python-робіт курсу «Кросплатформні засоби програмування».

Java-роботи зберігаються в репозиторії
[kzp-labv25-chyvantukh](https://github.com/Chyvantukh/kzp-labv25-chyvantukh).

Зміни реалізуються в окремих гілках від захищеної `main` і надходять через Pull Request.

[![Python CI](https://github.com/Chyvantukh/kzp-labv25-chyvantukh-python/actions/workflows/python.yml/badge.svg)](https://github.com/Chyvantukh/kzp-labv25-chyvantukh-python/actions/workflows/python.yml)

## Призначення

Пакунок `kzp_lab06` (LAB_06, варіант №25, предметна область «пекарня») читає
CSV-файл із виробами, обчислює маржу `price - cost`, відбирає записи з маржею
строго більшою за поріг `5.00` і зберігає текстовий звіт у UTF-8.

## Встановлення

Потрібен Python 3.11 або новіший.

```powershell
git clone https://github.com/Chyvantukh/kzp-labv25-chyvantukh-python.git
cd kzp-labv25-chyvantukh-python
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

У Linux і macOS середовище активується командою `source .venv/bin/activate`.

## Запуск

Вхідний CSV і вихідний файл звіту задаються явно:

```powershell
python -m kzp_lab06 --input data/input.csv --output reports/bakery_report.txt
```

Після встановлення пакунка доступна також команда:

```powershell
kzp-lab06 -i data/input.csv -o reports/bakery_report.txt
```

Переглянути версію встановленого пакунка можна командою
`python -m kzp_lab06 --version`:

```text
kzp-lab06 1.0.1
```

Поточна версія пакунка — `1.0.1`; відповідна назва Git-тега — `v1.0.1`.

| Параметр | Скорочено | Обов'язковий | Опис |
| --- | --- | --- | --- |
| `--input` | `-i` | так | шлях до вхідного CSV-файлу |
| `--output` | `-o` | так | шлях до текстового звіту; відсутні каталоги створюються |
| `--version` | — | ні | виводить версію пакета та завершує роботу |

Поріг маржі в CLI не налаштовується: використовується `5.00`
(`DEFAULT_MARGIN_THRESHOLD` в `analysis.py`).

### Формат вхідного CSV

Кодування UTF-8, перший рядок — заголовок рівно з полями
`name,kind,weight,cost,price,minutes` (порядок довільний):

```csv
name,kind,weight,cost,price,minutes
"Батон, французький",bread,450,18.50,24.00,40
Круасан,pastry,90,8.00,13.50,30
```

`name` і `kind` не можуть бути порожніми; `weight`, `cost`, `price` — скінченні
невід'ємні числа; `minutes` — невід'ємне ціле.

### Коди завершення

| Код | Значення |
| --- | --- |
| `0` | звіт збережено (також для CSV лише із заголовком) |
| `1` | помилка вхідного CSV (формат, значення, недоступний файл) або запису звіту; повідомлення виводиться в stderr |
| `2` | некоректні аргументи командного рядка (діагностика `argparse`) |

### Використання з коду

```python
from pathlib import Path

from kzp_lab06.analysis import make_summary
from kzp_lab06.loader import load_records
from kzp_lab06.reporting import generate_report

records = load_records(Path("data/input.csv"))
generate_report(records, Path("reports/bakery_report.txt"))

summary = make_summary(
    records, "weight", "cost", weight="Загальна вага", cost="Загальна собівартість"
)
```

## Перевірки

Ті самі перевірки запускаються в CI на Ubuntu, Windows і macOS (Python 3.11):

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

Код пакунка розміщується в `src/kzp_lab06/`, а тести — у `tests/`.
Результати лабораторної роботи описані в [REPORT.md](REPORT.md).