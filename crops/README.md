# Как составлять список

У каждой культуры будет свой сорт, например `wheat/chillaki.json`.

### Правило заполнения

Все должно быть как одного типа:

```json
{
  "database_version": "1.0.0",

  "crop": {
    "crop_id": null,
    "name": null,
    "scientific_name": null,
    "category": null,
    "description": null
  },

  "variety": {
    "variety_id": null,
    "name": null,
    "country_of_origin": null,
    "registration_year": null,
    "growth_type": null,
    "maturity": null,
    "recommended_regions": []
  },

  "requirements": {
    "climate": {
      "temperature": {
        "minimum": null,
        "optimal": null,
        "maximum": null
      },
      "growing_degree_days": null,
      "photoperiod": null,
      "frost_tolerance": null,
      "heat_tolerance": null,
      "drought_tolerance": null
    },

    "soil": {
      "ph": {
        "minimum": null,
        "optimal": null,
        "maximum": null
      },
      "texture": [],
      "drainage": null,
      "salinity_ec": {
        "optimal": null,
        "maximum": null
      },
      "organic_matter": null,
      "rooting_depth_cm": null
    },

    "water": {
      "seasonal_requirement_mm": {
        "minimum": null,
        "maximum": null
      },
      "irrigation_requirement": null,
      "waterlogging_tolerance": null,
      "soil_moisture": null,
      "crop_coefficients": {
        "initial": null,
        "development": null,
        "mid_season": null,
        "late_season": null
      }
    },

    "growth": {
      "growing_period_days": null,
      "growth_stages": [],
      "plant_height_cm": null,
      "root_depth_cm": null
    },

    "sowing": {
      "season": null,
      "sowing_period": null,
      "seeding_rate": null,
      "plant_spacing_cm": null,
      "row_spacing_cm": null
    },

    "nutrients": {
      "nitrogen": null,
      "phosphorus": null,
      "potassium": null,
      "sulfur": null,
      "micronutrients": []
    },

    "resistance": {
      "drought": null,
      "heat": null,
      "frost": null,
      "salinity": null,
      "waterlogging": null,
      "diseases": [],
      "pests": []
    }
  },

  "productivity": {
    "average_yield_t_ha": null,
    "maximum_yield_t_ha": null,
    "potential_yield_t_ha": null,
    "thousand_seed_weight_g": null,
    "quality_parameters": {}
  },

  "data_quality": {
    "overall_confidence": null,
    "regional_validation": null,
    "last_verified": null
  },

  "sources": []
}
```

И каждый параметр должен быть такого формата:

```json
{
  "value": {
    "min": 6.0,
    "max": 8.0
  },
  "unit": "pH",
  "data_type": "crop_reference",
  "confidence": "medium",
  "region": "Global",
  "source_ids": ["SRC003"]
}
```

Допустимые data_type:
|Тип|Значение|
| --- | --- |
|variety_specific| Данные конкретного сорта|
|crop_reference |Общие данные по культуре |
| regional_reference | Данные определённого региона|
|estimated | Расчётные значения|
|unknown | Данные отсутствуют|

## Проверка профилей M1

Из корня проекта запустите `uv run --frozen python -m pytest -q`. См. [описание проверки](../data/crop_catalog/README.md), [реестр источников и пробелов](../data/crop_catalog/INVENTORY.md) и [научные пояснения](../SCIENCE.md).

- Поле `sources` содержит идентификаторы из [общего каталога](../data/crop_catalog/sources.json). Тип публикации хранится в каталоге. Поле `data_type` описывает область применимости значения.
- Для неизвестного параметра используйте объект с `value: null`, `data_type: "unknown"`, `confidence: "low"`, единицей измерения и описанием контекста в `region`. Если контекст отсутствует, укажите `"Unknown"`. В `source_ids` можно перечислить источники, объясняющие пробел или противоречие.
- Допустимые уровни уверенности для параметров — `low`, `low_to_medium`, `medium`, `high`. Это экспертные метки. Списки текстур и стадий роста содержат описания без индивидуальных ссылок.
- В профиле Chillaki срок созревания разделён по регионам. Массив `productivity.yield_observations` хранит условия каждого наблюдения в поле `condition`. В профиле моркови исторические урожаи разделены по регионам и периодам. Эти значения требуют учёта условий опыта.
