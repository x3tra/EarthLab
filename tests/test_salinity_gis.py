"""Check area weighting, NoData handling and the GIS fallback for salinity."""

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box, mapping

from earthlab.salinity_gis import summarize
from earthlab.suitability.salinity import response


def test_weighted_ece_requires_full_field_coverage(tmp_path):
    file = tmp_path / "ece.tif"
    nodata = 4294967295
    pixels = np.array([[0, 4000, nodata]], dtype="uint32")
    with rasterio.open(
        file, "w", driver="GTiff", width=3, height=1, count=1,
        dtype="uint32", crs="EPSG:4326", transform=from_origin(60, 42, 0.01, 0.01),
        nodata=nodata,
    ) as raster:
        raster.write(pixels, 1)

    covered = summarize(mapping(box(60.005, 41.991, 60.02, 41.999)), file)
    assert covered["valid_field_fraction"] == pytest.approx(1)
    assert covered["ece_ds_m"] == pytest.approx(2.667)
    partial = summarize(mapping(box(60.01, 41.991, 60.03, 41.999)), file)
    assert partial["valid_field_fraction"] == pytest.approx(0.5)
    assert partial["ece_ds_m"] is None
    outside = summarize(mapping(box(59, 41, 59.1, 41.1)), file)
    assert outside["valid_field_fraction"] == 0
    assert outside["ece_ds_m"] is None


def test_mapped_topsoil_is_scored_and_explicit_inputs_take_precedence():
    report = {"salinity_gis": {"ece_ds_m": 20}}
    factor, evidence = response("Barley", report, {})
    assert factor == pytest.approx(0.4)
    assert evidence["input"] == "gis"
    report.update(salinity_ece_ds_m=0, salinity_method="saturated_paste_extract")
    factor, evidence = response("Barley", report, {})
    assert factor == 1
    assert evidence["input"] == "laboratory"
    factor, evidence = response("Barley", report, {"salinity": 28})
    assert factor == 0
    assert evidence["input"] == "scenario"
