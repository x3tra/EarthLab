# M5 enterprise budgets

Run `uv run python -m earthlab.economics data/economics/hand-check.json` from the repository root. All figures and screening decisions in that file are fictional. For a research run, supply the M4 decision for each crop on the same field, region and accounting period. See the M5 section of SCIENCE.md for the equations and evidence gaps.

Each scenario has its own complete cost and sales ledger. Enter actual or scenario-specific tonnes sold per hectare, receipt dates and prices in UZS per tonne. Split instalments into separate rows. Enter each cost in UZS per hectare with a payment date (valuation date for noncash items). Cite the dated invoice, receipt, interview or scenario derivation in each source field. Include all seven named variable categories, with explicit sourced zeros for inapplicable items, plus other relevant costs. Mark imputed family labour as noncash. Assign fixed costs to the field before entering per-hectare values. Coverage flags record the analyst's assessment and require supporting records.

The JSON output includes each scenario's eligible crops in descending whole-field gross margin, with crop IDs breaking exact ties. A loss can still fit the opening budget. An empty ranking means no candidate passed every check. Missing evidence appears on the affected crop and scenario. Decimal monetary results are serialized as strings.

## Historical evidence collected

For Khorezm wheat in 2005, surveyed production cost averaged about USD 296/ha. In the marketed wheat account, seed, fertilizer, labour, harvesting and irrigation respectively represented 10%, 19%, 3.1%, 5.4% and 3.3% of the sale price per tonne. The study also records delayed transfers. These regional historical figures lack individual payment dates and quantities sold per hectare, so the example ledger uses separate fictional values. [Rudenko (2008), pp. 122–124, Figure 5.7](https://www.zef.de/fileadmin/webfiles/downloads/projects/khorezm/downloads/Publications/Doctoral_Theses/Rudenko_2008.pdf#page=141).
