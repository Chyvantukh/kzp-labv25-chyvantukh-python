# kzp-labv25-chyvantukh-python

Окремий репозиторій для Python-робіт курсу «Кросплатформні засоби програмування».

Java-роботи зберігаються в репозиторії
[kzp-labv25-chyvantukh-java](https://github.com/Chyvantukh/kzp-labv25-chyvantukh-java).

Зміни реалізуються в окремих гілках від захищеної `main` і надходять через Pull Request.

[![Python CI](https://github.com/Chyvantukh/kzp-labv25-chyvantukh-python/actions/workflows/python.yml/badge.svg)](https://github.com/Chyvantukh/kzp-labv25-chyvantukh-python/actions/workflows/python.yml)

## Призначення

Пакунок `kzp_lab` (LAB_07, варіант №25, предметна область «пекарня») читає
CSV-файл, створює типізовані об'єкти виробів, обчислює маржу `price - cost`,
відбирає записи з маржею строго більшою за `5.00` і зберігає текстовий звіт
у UTF-8. Назва дистрибутива — `kzp-labv25-chyvantukh-python`, версія — `2.0.0`;
модульний запуск: `python -m kzp_lab`.

### Об'єктна модель

`BakeryItem` перевіряє та нормалізує спільні поля виробу. `Bread` і `Pastry`
успадковують цю модель, додають власні атрибути (`flour_type` і `crust_type`
для хліба, `filling` для випічки) та можуть враховувати відповідні додаткові
витрати під час розрахунку маржі. `MarginCalculable` задає структурний
інтерфейс для поліморфного аналізу без вимоги успадкування від конкретного
базового класу.

`BakerySummary` — заморожений dataclass зі зведеними результатами. Він блокує
переприсвоєння полів об'єкта, реалізує порівняння за загальною маржею та
доступ до значень за ключем для сумісності з формуванням звіту. Це не робить
вкладені словники глибоко незмінними.

Аналіз також приймає `Mapping`, щоб зберегти сумісність із записами-словниками.
У форматі CSV та текстового звіту зміни немає: спеціалізовані поля підтипів
не додаються до цих зовнішніх форматів.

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

Для локальної збірки wheel встановіть інструменти збірки та перевірте пакет у
чистому середовищі:

```powershell
python -m build --wheel
python -m venv .venv-wheel
.\.venv-wheel\Scripts\python -m pip install --no-deps (Get-ChildItem dist\*.whl).FullName
.\.venv-wheel\Scripts\python -m kzp_lab --version
```

У Linux і macOS замість `.venv-wheel\Scripts\python` використовуйте
`.venv-wheel/bin/python`.

## Запуск

Вхідний CSV і вихідний файл звіту задаються явно:

```powershell
python -m kzp_lab --input data/input.csv --output reports/bakery_report.txt
```

Після встановлення пакунка доступна також команда:

```powershell
kzp-lab -i data/input.csv -o reports/bakery_report.txt
```

Переглянути версію встановленого пакунка можна командою
`python -m kzp_lab --version`:

```text
kzp-lab 2.0.0
```

Поточна версія пакунка — `2.0.0`.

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

from kzp_lab.analysis import make_summary
from kzp_lab.loader import load_records
from kzp_lab.reporting import generate_report

records = load_records(Path("data/input.csv"))
generate_report(records, Path("reports/bakery_report.txt"))

summary = make_summary(
    records, "weight", "cost", weight="Загальна вага", cost="Загальна собівартість"
)
```

## Перевірки та пакетування

Ті самі перевірки запускаються в CI на Ubuntu, Windows і macOS (Python 3.11):

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

Збірка wheel:

```powershell
python -m build --wheel
```

Код пакунка розміщується в `src/kzp_lab/`, а тести — у `tests/`. Тести
охоплюють валідацію моделей і підтипів, структурний аналіз об'єктів та
словників, граничне значення маржі, формат звіту, CSV-помилки і CLI. Докладний
опис LAB_07 наведено в [REPORT.md](REPORT.md).