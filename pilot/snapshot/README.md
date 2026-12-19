# Public inputs · 19 December 2026

[Manifest](manifest.json) records requests and SHA-256 of saved outputs. See [rebuild instructions](../README.md). Raster extent includes neighbours. Mask by polygon before reporting. Coordinates are WGS84 longitude, latitude.

- OCHA ROCCA via [geoBoundaries](https://www.geoboundaries.org/api/current/gbOpen/UZB/ADM2/), CC BY 3.0 IGO. Extracted Urgench from 2020 ADM2. See metadata.json for source and version.
- [ESA WorldCover](https://esa-worldcover.org/en/data-access) 2021 v200, CC BY 4.0, 10 m nominal. cover.tif class 40 indicates cropland. No current-use, crop identity or irrigation inference.
- [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/), dem.tif, surface elevation in metres, nominal 30 m. See the [provider licence and notices](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM). Unsuitable for levelling design.
- [ISRIC SoilGrids](https://docs.isric.org/globaldata/soilgrids/SoilGrids_faqs.html), CC BY 4.0, modelled means at nominal 250 m resampled by WCS to geographic coordinates. Depths in cm in filenames. Divide phh2o by 10 for pH in water and soc by 10 for g/kg organic carbon. Clay, sand and silt in g/kg. WCS returned zeros without a nodata flag. Exclude cells with zero pH across corresponding layers and treat other zeros as unresolved pending mask verification. No ECe layer.
- [Open-Meteo historical API](https://open-meteo.com/en/docs/historical-weather-api), CC BY 4.0, ECMWF/Copernicus ERA5-Land (~0.1°) air temperature at 2 m in °C and ERA5 (~0.25°) precipitation in mm/day. Single query near the site (41.57 N, 60.51 E), local days. Ignore the entirely null ERA5-Land precipitation series. Reanalysis cannot resolve field weather. Check terms before commercial use.

### Attribution for the dem.tif crop

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
