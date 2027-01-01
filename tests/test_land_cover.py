"""Check that mixed and incomplete map coverage cannot label the entire field as bare."""

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import box, mapping

from earthlab import land_cover


@pytest.mark.parametrize(("codes", "valid_fraction"), [([60, 40], 1), ([60, 0], 0.5)])
def test_mixed_coverage_leaves_field_class_unset(tmp_path, monkeypatch, codes, valid_fraction):
    path = tmp_path / "cover.tif"
    with rasterio.open(
        path, "w", driver="GTiff", width=2, height=1, count=1,
        dtype="uint8", crs="EPSG:4326", nodata=0,
        transform=from_origin(60, 42, 0.01, 0.01),
    ) as dataset:
        dataset.write(np.array([codes], dtype=np.uint8), 1)
    monkeypatch.setattr(land_cover, "RASTER", path)

    cover = land_cover.summarize(mapping(box(60, 41.99, 60.02, 42)))

    assert cover["valid_field_fraction"] == pytest.approx(valid_fraction)
    assert cover["bare_fraction"] == pytest.approx(0.5)
    assert cover["class"] is None
    assert land_cover.evidence({"land_cover_gis": cover})["requires_site_verification"] is False
