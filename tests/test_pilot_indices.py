"""Numerical and archive checks for the pilot vegetation products."""
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import rasterio

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('pilot_indices', ROOT / 'research/urgench/download_indices.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_index_equations_and_mask():
    bands = {k: np.array([[value, value]], dtype='float32')
             for k, value in {'nir': .6, 'red': .2, 'blue': .1, 'swir16': .3}.items()}
    result = module.indices(bands, np.array([[True, False]]))
    for name, expected in {'ndvi': .5, 'evi': 1/2.05, 'ndmi': 1/3}.items():
        assert np.isclose(result[name][0, 0], expected)
        assert np.isnan(result[name][0, 1])
    bands['red'] = -bands['nir']
    assert np.isnan(module.indices(bands, np.ones((1, 2), dtype=bool))['ndvi']).all()


def test_saved_sources_and_index_rasters():
    data = ROOT / 'research/urgench/indices_c1'
    manifest = json.loads((data / 'manifest.json').read_text())
    for name, digest in manifest['sha256'].items():
        assert hashlib.sha256((data / name).read_bytes()).hexdigest() == digest
    summary = json.loads((data / 'sentinel2.json').read_text())
    assert len(summary['observations']) == 9
    for row in summary['observations']:
        with rasterio.open(data / row['scene'] / 'indices.tif') as src:
            assert src.count == 3 and src.res == (20, 20)
            for i, key in enumerate(('ndvi', 'evi', 'ndmi'), 1):
                arr = src.read(i)
                values = arr[np.isfinite(arr)]
                assert ((values >= -1) & (values <= 1)).all()
                if values.size:
                    assert np.isclose(values.mean(), row['means'][key])
    modis = json.loads((data / 'vegetation.json').read_text())
    assert modis['complete'] and modis['observations']


def test_offline_pilot_contains_downloaded_sources():
    data = ROOT / 'research/urgench/indices_c1'
    pilot = json.loads((ROOT / 'pilot/urgench-example.json').read_text())
    assert pilot['sentinel2'] == json.loads((data / 'sentinel2.json').read_text())
    assert not pilot['vegetation']['complete']
    assert pilot['vegetation']['observations'] == json.loads((data / 'vegetation.json').read_text())['observations']
