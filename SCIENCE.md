# EarthLab · Urgench pilot research

## M2 Urgench District

**Exploratory protocol frozen 19 December 2026, before farm outcomes.** [Pilot map and inputs](pilot/README.md). The [district salinity study](https://journal.namdu.uz/archive/2026-issue-9/analysis-of-salinization-of-irrigated-soils-in-the-urgench-district-of-the-khore) describes 14 irrigation tracts. Its abstract motivates sampling across tracts. No underlying samples have been linked to the site.

Compare whole-field winter bread wheat and winter grain barley under canal-fed surface irrigation. Enrol October 2024 sowings and follow through June 2025 for a retrospective feasibility study. This is a record selection window, with no claim about optimal dates. Verify actual water delivery, harvest date and winter cultivar before inclusion. Keep Chillaki and Mavlona as author candidates only. Dobrinya 3 cannot stand in for Mavlona.

[FAO Irrigation and Drainage Paper 29 Rev. 1, Table 4, notes 2 and 4](https://www.fao.org/4/t0234e/t0234e03.htm) lists 100% yield potential at root-zone ECe 6.0 dS/m for bread wheat and 8.0 for grain barley. ECe uses saturated soil paste extract at 25 °C. The same source cautions about upper-soil ECe above 4–5 during establishment for both. These are general reference points, with different growth stages and sampling depths. Neither a local cutoff nor a prediction of absolute yield follows. Require original trial checks and local validation before setting any decision threshold. Keep water EC, soil pH and soil ECe separate.

### Independent records needed

Zero permission-cleared farm records available in each category below. Record consent scope, retention and reuse rights before ingestion. Store identity keys and exact boundaries separately under restricted access outside Git. Use random farm and field IDs for analysis.

| Record | Collect for each candidate |
|---|---|
| Land and soil | Surveyed boundary, dated georeferenced replicate samples by depth, pre-sowing and establishment ECe, lab method, texture, pH and drainage |
| Irrigation | Allocation, dates, measured m³ delivered, meter method, water EC and interruptions |
| Outcome | Cultivar, sowing, emergence, management, failure reason, dated weigh tickets, moisture, marketable tonnes and hectares |
| Economics | Opening budget, dated invoices and payments for seed, labour, water, nutrients, machinery, harvest and transport, noncash items, dated farm-gate receipts in UZS/t |

### Held-out evaluation

Reserve entire farms by seeded random split (seed 20261219, 30% holdout within crop/tract where possible, shared farms assigned once). Freeze rules on development farms. Use one prespecified field per independent test farm per crop. Two agronomists blinded to predictions review measured conditions and harvest. Label suitable if marketable grain harvested without documented environmental failure, unsuitable if environmental failure prevented marketable harvest, otherwise unknown including disagreement. Report unknowns separately. Never label an unplanted alternative.

Compare the same pre-sowing rules using district development medians versus field GIS for spatial variables, holding measured critical inputs constant. Abstain on missing critical inputs. Exclude future weather from predictions. Require at least 80% classified coverage among labelled cases per crop and a lower false-suitable fraction among positive calls than baseline at matched coverage. Compare predicted affordability against actual maximum cumulative cash outflows less receipts exceeding opening budget. Compare overrun frequency with and without filtering on the same observed choices and report retained share. Require fewer overruns and at least 80% retention of actually affordable choices.

For each crop require one-sided 95% exact upper error bounds ≤10% for false suitability and ≤5% for overruns among accepted cases. With zero errors the bound is 1 − 0.05^(1/n), requiring 29 positive and 59 affordable independent test farms respectively. These are minimum safety screens, insufficient to establish comparative power. Report paired farm bootstrap intervals for improvements and withhold claims if intervals include zero, denominators are insufficient or dependence invalidates the bounds. These targets are project choices. Access and sample size remain unconfirmed.

## M2.5 Field planner

**Interface experiment · 19 December 2026.** The [saved example](src/earthlab/web/README.md) separates mapped context from fictional decision inputs. WGS84 ellipsoidal area of the M2 rectangle is 14.823866 ha. The central SoilGrids pixel gives pH 7.5 (water, 0–5 cm). Nearby 273-day mean daily ERA5-Land air temperature is 11.7 °C and cumulative ERA5 precipitation rounds to 74 mm. These point summaries give context only. They cannot establish root-zone salinity or irrigation. New boundaries inherit none of them.

**Fictional fixtures only.** The planning form starts with 4,500 m³/ha seasonal irrigation, 150,000,000 UZS cash and 3.5 dS/m ECe. The following values were chosen to exercise the interface. They have no evidentiary status and must never enter the crop inventory or a field recommendation.

| Example | Min water m³/ha | Max ECe dS/m | Sold t/ha | UZS/t | Variable UZS/ha |
|---|---:|---:|---:|---:|---:|
| Winter wheat | 4,200 | 5 | 5 | 3,200,000 | 11,000,000 |
| Winter barley | 3,400 | 7 | 4 | 2,900,000 | 8,000,000 |

Both inclusive conditions and a known ECe are required. Assume all variable expenses paid before any sales. Cash required equals hectares × variable cost per hectare. Revenue equals hectares × marketable t/ha × UZS/t. Round each whole-field amount to UZS before subtracting costs for gross margin. Fixed costs are excluded. Downside multiplies yield and price by 0.75 and 0.80 respectively. Upside uses 1.15 and 1.10. These are sensitivity examples without assigned probabilities. Changing the season does not forecast yield.

For the default plan, wheat requires 163,062,529 UZS and returns a sample gross margin of 74,119,331 UZS. Barley requires 118,590,930 UZS and returns 53,365,919 UZS. Only barley fits the sample budget. Unknown ECe withholds both options. A real comparison requires the M2 evidence and M3–M6 validation.

## M3 field geometry

The field input record uses longitude then latitude on WGS84. Ring orientation
is normalized for area calculation so interior rings subtract area regardless
of their input order. Geodesic edges bound the area on the ellipsoid. Divide
square metres by 10,000 to obtain hectares. The synthetic pilot rectangle is
approximately 14.8 ha. Its coordinates describe a test window. Seasonal
irrigation supply is user-reported in cubic metres per hectare. A missing
supply is unknown and an explicit zero means no supply.

## M3 polygon soil estimates

Intersect the field with each overlapping WCS export pixel in EPSG:6933
(equal-area). Approximate polygon edges by straight segments between projected
vertices. Divide each valid intersection area by the sum of valid areas for
the mean and by the total field area for coverage. Mask each depth using the
corresponding pH layer and omit unresolved zeros and raster nodata. Convert
pH and organic carbon using the snapshot's scale factors before reporting.
Keep depths separate. The 0–5 cm pilot pH index averages 7.529 across six
export pixels (range 7.5–7.6). This arithmetic summary describes mapped pH
predictions. The pixel range describes spatial variation and cannot quantify
model error. The nominal 250 m source grid and resampling limit field-scale
interpretation. Local measurements for validation are still unavailable.

## Field and season acquisition

The server collects the four pilot soil depths and daily weather for each
drawn boundary and October–June season. Weather outside the pilot cache uses
a representative point in the polygon. Within 60.49–60.52° E and
41.55–41.58° N the 2024 pilot season reuses the documented nearby query.
The provider's returned grid location and source URL are retained.
For ongoing seasons request archived dates through five days before today
and flag incomplete coverage. Salinity, irrigation supply and local
observations still require independent inputs.
