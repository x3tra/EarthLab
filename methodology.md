# List of Crops

## 1. Cereal Crops (Зерновые)

| Crop   | Selected Variety | Data Availability |
| ------ | ---------------- | ----------------- |
| Wheat  | Chillaki         | A                 |
| Rice   | Avangard         | A                 |
| Barley | Mavlona          | A                 |

## 2. Industrial Crops (Технические культуры)

| Crop    | Selected Variety | Data Availability |
| ------- | ---------------- | ----------------- |
| Cotton  | Buxoro-6         | A                 |
| Sesame  | Tashkent-122     | A                 |

## 3. Vegetables (Овощные)

| Crop   | Selected Variety  | Data Availability |
| ------ | ----------------- | ----------------- |
| Tomato | Surxon-142        | A                 |
| Potato | Sante             | A                 |
| Carrot | Mirzoi Yellow 304 | A                 |

---

## Data Availability Classification

- **A — Good variety-specific data:** Scientific publications, field trials, or official documentation provide specific agronomic characteristics for the selected variety.
- **B — Limited variety-specific data:** The variety is documented or registered, but additional research is required to establish its agronomic requirements.

## Recommended Data Sources

1. **FAO** — crop water requirements, evapotranspiration and crop coefficients (Kc).
2. **ICARDA** — drought tolerance, salinity tolerance, cereal and legume research.
3. **CIMMYT** — wheat and maize research.
4. **World Vegetable Center** — vegetable crop research.
5. **Uzbekistan State Variety Register** — officially registered varieties and recommended growing regions.

## Database Development Priorities

1. Collect verified agronomic data for all selected varieties.
2. Prioritize varieties classified as A.
3. Conduct additional research for varieties classified as B.
4. Find suitable replacements for maize and onion.
5. Record the source, geographical region, measurement unit and confidence level for every parameter.

## Required Agronomic Parameters

Each variety should have the following parameters where reliable data is available:

### Climate Requirements

- Minimum temperature
- Optimal temperature
- Maximum temperature
- Growing degree days (GDD)
- Growing season length
- Heat tolerance
- Frost tolerance

### Soil Requirements

- Optimal soil pH
- Minimum and maximum soil pH
- Soil salinity tolerance (EC)
- Soil texture preference
- Soil organic matter requirements
- Nitrogen requirements
- Phosphorus requirements
- Potassium requirements

### Water Requirements

- Seasonal water requirement (mm)
- Optimal soil moisture
- Drought tolerance
- Waterlogging tolerance
- Crop coefficient (Kc) by growth stage

### Growth Characteristics

- Growing period (days)
- Root depth
- Plant height
- Growth stages
- Sowing season
- Recommended sowing density

### Productivity

- Average yield (t/ha)
- Maximum recorded yield (t/ha)
- Harvest index
- Yield response to water stress

## Data Quality Rules

Every parameter in the Crop Requirements Database must include:

- `value` — measured or documented value.
- `unit` — measurement unit.
- `source` — original research or official documentation.
- `source_type` — field trial, scientific publication, official register or FAO reference.
- `region` — geographical location where the data was collected.
- `confidence` — high, medium or low.

Unknown parameters must be stored as `null`, not replaced with invented estimates.

**Important:** Distinguish between variety-specific characteristics and general crop requirements. Do not assume that a characteristic documented for a crop applies identically to every variety.

### Data sources
We are using publicly open sattelite sources to all data nescessary.
| Source | param |
| --- | --- |
| NDVI, EVI | MOD13Q1.061 |
| Land Surface Temperature (Day/Night) | MOD11A2.061 |
| Evapotranspiration (Actual ET, Potential ET) | MOD16A2GF.061 |
| Elevation, Slope, Aspect | SRTMGL1_NC.003 |
| Land Cover | MCD12Q1.061 |
| Precipitation | GPM IMERG |
| Soil Moisture | SMAP |
| NDMI, SAVI | Sentinel-2 |
| Soil pH | SoilGrids |
| Soil Texture | SoilGrids |
| Sand, Silt, Clay Content | SoilGrids |
| Soil Organic Carbon (SOC) | SoilGrids |
| Bulk Density | SoilGrids |
| Cation Exchange Capacity (CEC) | SoilGrids |
| Soil Nitrogen | SoilGrids |
| Air Temperature (Min, Max, Mean) | ERA5-Land |
| Frost Days | ERA5-Land |
| Growing Degree Days (GDD) | Calculated from ERA5-Land |
| Reference Evapotranspiration (ET₀) | ERA5-Land / FAO-56 |
| Aridity Index | Calculated from precipitation and ET₀ |
| Solar Radiation | ERA5-Land |
| Wind Speed | ERA5-Land |
| Relative Humidity | ERA5-Land |
