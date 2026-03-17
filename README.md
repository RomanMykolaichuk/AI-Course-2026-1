# Reward Score Prototype

Прототип інформаційно-аналітичної системи для розрахунку грошових винагород (балів) екіпажам за результатами бойової роботи.

## Структура проєкту

- `data_generator.py` — генерація синтетичних даних довільної довжини.
- `pipeline.py` — нормалізація, навчання моделі, експорт.
- `data/synthetic_reports.csv` — згенерований CSV з ознаками і міткою.
- `model/reward_model.json` — коефіцієнти моделі + scaler для дистанції.
- `model/metrics.json` — MAE і розміри train/test.
- `web/index.html` — локальний веб‑інтерфейс.
- `web/script.js` — in‑browser inference і логіка.
- `web/sample_report.json` — приклад структури звіту.
- `report_generator.py` — генерація синтетичного JSON‑звіту під веб‑дашборд.

## Швидкий старт

1. Встановіть залежності:

```bash
pip install numpy pandas scikit-learn
```

2. Згенеруйте дані та навчіть модель:

```bash
python pipeline.py
```

Навчання на вказаному файлі:

```bash
python pipeline.py --data data/custom_reports.csv
```

Окремо можна згенерувати CSV довільної довжини:

```bash
python data_generator.py -n 5000 -o data/custom_reports.csv
```

3. Відкрийте `web/index.html` у браузері.

Якщо модель не підвантажилась автоматично, виберіть `model/reward_model.json` у полі **Файл моделі**.

## Генерація JSON‑звіту

```bash
python report_generator.py -c 10 --min-missions 3 --max-missions 8 -o web/sample_report.json
```

## Формат JSON‑звіту

```json
{
  "crews": [
    {
      "crew_id": "ALPHA-1",
      "missions": [
        {"target_type": 2, "action_type": 0, "distance_km": 12.5, "operation_time": 1}
      ]
    }
  ]
}
```

## Ознаки

- `TargetType` (0..4): жива сила, ББМ, танк, ППО/РЕБ, авіація/ракети
- `ActionType` (0..1): 0 — знищення, 1 — захоплення
- `Distance_km` (0.1..50.0)
- `OperationTime` (0..1): 0 — день, 1 — ніч

## Модель

Лінійна регресія (`LinearRegression`) з нормалізацією дистанції на основі min/max у датасеті. Експорт у `model/reward_model.json` для використання в браузері.
