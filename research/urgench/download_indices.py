"""Archive monthly Sentinel-2 samples and the MODIS series for the pilot.

Run: uv run --frozen python research/urgench/download_indices.py
Existing downloads are reused; delete the indices_c1 directory to refresh sources.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from rasterio.vrt import WarpedVRT
from rasterio.warp import transform_geom
from rasterio.windows import from_bounds, transform as window_transform
import requests
from shapely.geometry import shape

from earthlab.indicators import vegetation

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'indices_c1'
API = 'https://earth-search.aws.element84.com/v1/search'


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def fetch(url):
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    return response.content


def indices(bands, valid):
    n, r, b, s = (bands[k] for k in ('nir', 'red', 'blue', 'swir16'))
    result = {}
    for name, numerator, denominator in (
        ('ndvi', n-r, n+r), ('evi', 2.5*(n-r), n+6*r-7.5*b+1),
        ('ndmi', n-s, n+s),
    ):
        mask = valid & (np.abs(denominator) > 1e-6)
        value = np.full(n.shape, np.nan, dtype='float32')
        np.divide(numerator, denominator, out=value, where=mask)
        value[(value < -1) | (value > 1)] = np.nan
        result[name] = value
    return result


def main():
    OUT.mkdir(exist_ok=True)
    boundary = json.loads((ROOT / 'window.geojson').read_text())
    polygon = shape(boundary['geometry'])
    start, end = date(2024, 10, 1), date(2025, 6, 30)
    query = {'collections': ['sentinel-2-c1-l2a'], 'bbox': list(polygon.bounds),
             'datetime': f'{start}T00:00:00Z/{end}T23:59:59Z',
             'query': {'eo:cloud_cover': {'lt': 20}}, 'limit': 100}
    catalog = OUT / 'search.json'
    if not catalog.exists():
        response = requests.post(API, json=query, timeout=90)
        response.raise_for_status()
        write_json(catalog, response.json())
    data = json.loads(catalog.read_text())
    page = data
    while next_link := next((link for link in page.get('links', []) if link['rel'] == 'next'), None):
        response = requests.request(next_link.get('method', 'GET'), next_link['href'],
                                    json=next_link.get('body'), timeout=90)
        response.raise_for_status()
        page = response.json()
        data['features'].extend(page['features'])
    data['links'] = [link for link in data.get('links', []) if link['rel'] != 'next']
    write_json(catalog, data)
    # One lowest tile-cloud scene per month, not a complete seasonal archive.
    selected = {}
    for item in data['features']:
        month = item['properties']['datetime'][:7]
        key = (item['properties']['eo:cloud_cover'], item['id'])
        if month not in selected or key < selected[month][0]:
            selected[month] = key, item
    rows = []
    for month, (_, item) in sorted(selected.items()):
        folder = OUT / item['id']
        folder.mkdir(exist_ok=True)
        write_json(folder / 'item.json', item)
        with rasterio.open(item['assets']['swir16']['href']) as ref:
            geom = transform_geom('EPSG:4326', ref.crs, boundary['geometry'])
            bounds = shape(geom).bounds
            window = from_bounds(*bounds, ref.transform).round_offsets().round_lengths()
            affine = window_transform(window, ref.transform)
            height, width = int(window.height), int(window.width)
            crs = ref.crs
        inside = geometry_mask([geom], (height, width), affine, invert=True)
        bands = {}
        valid = inside.copy()
        def read_band(band):
            asset = item['assets'][band]
            path = folder / f'{band}.tif'
            if not path.exists():
                with rasterio.open(asset['href']) as src:
                    with WarpedVRT(src, crs=crs, transform=affine, width=width,
                                   height=height, resampling=Resampling.nearest if band == 'scl'
                                   else Resampling.average) as vrt:
                        pixels = vrt.read(1)
                with rasterio.open(path, 'w', driver='GTiff', width=width, height=height,
                                   count=1, dtype=pixels.dtype, crs=crs, transform=affine,
                                   nodata=0, compress='deflate') as dst:
                    dst.write(pixels, 1)
            with rasterio.open(path) as src:
                raw = src.read(1)
            return band, raw, asset
        with ThreadPoolExecutor(max_workers=3) as pool:
            downloaded = list(pool.map(read_band, ('red', 'blue', 'nir', 'swir16', 'scl')))
        for band, raw, asset in downloaded:
            if band == 'scl':
                valid &= np.isin(raw, [4, 5])
            else:
                meta = asset['raster:bands'][0]
                bands[band] = raw.astype('float32') * meta['scale'] + meta.get('offset', 0)
                valid &= (raw != 0) & (bands[band] >= 0)
        values = indices(bands, valid)
        with rasterio.open(folder / 'indices.tif', 'w', driver='GTiff', width=width,
                           height=height, count=3, dtype='float32', crs=crs,
                           transform=affine, nodata=float('nan'), compress='deflate') as dst:
            for i, (name, value) in enumerate(values.items(), 1):
                dst.write(value, i)
                dst.set_band_description(i, name.upper())
        row = {'date': item['properties']['datetime'], 'scene': item['id'],
               'tile_cloud_percent': item['properties']['eo:cloud_cover'],
               'window_pixels': int(inside.sum()),
               'valid_pixels': int(valid.sum()),
               'valid_fraction': round(float(valid.sum()/inside.sum()), 4),
               'means': {k: float(np.nanmean(v)) if np.isfinite(v).any() else None
                         for k, v in values.items()}}
        rows.append(row)
        print(month, row['valid_fraction'], row['means'], flush=True)
    raw_dir = OUT / 'modis_raw'
    raw_dir.mkdir(exist_ok=True)
    def archived_download(url):
        path = raw_dir / (hashlib.sha256(url.encode()).hexdigest() + '.json')
        if not path.exists():
            path.write_bytes(fetch(url))
        return path.read_bytes()
    pilot = json.loads((ROOT.parents[1] / 'pilot/urgench-example.json').read_text())
    cached = pilot.get('vegetation', {})
    if (pilot['season_start'] == str(start) and pilot['season_end'] == str(end)
            and cached.get('point_lon_lat') == [round(polygon.centroid.x, 5), round(polygon.centroid.y, 5)]
            and cached.get('complete')):
        modis = cached
        write_json(OUT / 'modis_provenance.json', {
            'origin': 'Existing offline pilot vegetation record; original source URLs and hashes retained',
            'raw_api_payloads_available': False,
            'note': 'Complete matching pilot record reused; no network refresh required'})
    else:
        modis = vegetation(polygon.centroid, start, end, archived_download)
    write_json(OUT / 'vegetation.json', modis)
    summary = {'product': 'Sentinel-2 L2A', 'provider': 'Copernicus / Element 84 Earth Search',
               'search_url': API, 'query': query, 'boundary': boundary,
               'grid_m': 20, 'selection': 'Lowest tile cloud percentage per month, <20%; monthly samples only',
               'quality': 'SCL 4/5 only; polygon pixel centres; no-data and negative reflectance excluded',
               'reflectance': 'DN * STAC raster:bands scale + offset; retain item metadata for audit',
               'formulas': {'ndvi': '(B08-B04)/(B08+B04)',
                            'evi': '2.5*(B08-B04)/(B08+6*B04-7.5*B02+1)',
                            'ndmi': '(B08-B11)/(B08+B11)'},
               'limitations': 'Monthly samples; no gap filling. Tile cloud cover does not describe window clouds. Indices outside [-1,1] excluded. No calibrated soil moisture or yield estimates.',
               'observations': rows}
    write_json(OUT / 'sentinel2.json', summary)
    files = {str(p.relative_to(OUT)): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in OUT.rglob('*') if p.is_file() and p.name != 'manifest.json'}
    write_json(OUT / 'manifest.json', {'retrieved_utc': datetime.now(timezone.utc).isoformat(),
                                     'sha256': files})


if __name__ == '__main__':
    main()
