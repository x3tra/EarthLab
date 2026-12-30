"""Build the planner's coarse land-cover raster from ESA WorldCover 2021 v200."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import rasterio
from rasterio.errors import RasterioIOError
from rasterio.transform import from_origin

BASE = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
TILE_SIZE = 1125
WEST, SOUTH, EAST, NORTH = 54, 36, 75, 48


def tile(origin):
    """Read the 32× categorical overview without downloading the full tile."""
    lat, lon = origin
    name = f"ESA_WorldCover_10m_2021_v200_N{lat:02d}E{lon:03d}_Map.tif"
    with rasterio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_TIMEOUT="25",
        GDAL_HTTP_MAX_RETRY="2",
    ), rasterio.open(BASE + name, overview_level=4) as dataset:
        if dataset.shape != (TILE_SIZE, TILE_SIZE):
            raise RasterioIOError(f"Unexpected overview dimensions for {name}")
        return origin, dataset.read(1, masked=True).filled(0)


def main():
    origins = [(lat, lon) for lat in range(SOUTH, NORTH, 3)
               for lon in range(WEST, EAST, 3)]
    mosaic = np.zeros(((NORTH - SOUTH) // 3 * TILE_SIZE,
                       (EAST - WEST) // 3 * TILE_SIZE), dtype=np.uint8)
    with ThreadPoolExecutor(max_workers=6) as pool:
        for (lat, lon), values in pool.map(tile, origins):
            row, col = (NORTH - lat - 3) // 3 * TILE_SIZE, (lon - WEST) // 3 * TILE_SIZE
            mosaic[row:row + TILE_SIZE, col:col + TILE_SIZE] = values
    pixel = 3 / TILE_SIZE
    path = Path(__file__).with_name("worldcover-2021-central-asia.tif")
    with rasterio.open(
        path, "w", driver="GTiff", width=mosaic.shape[1], height=mosaic.shape[0],
        count=1, dtype="uint8", crs="EPSG:4326", nodata=0,
        transform=from_origin(WEST, NORTH, pixel, pixel), compress="deflate", tiled=True,
    ) as dataset:
        dataset.write(mosaic, 1)
        dataset.update_tags(source="ESA WorldCover 2021 v200", license="CC BY 4.0", overview_factor=32)


if __name__ == "__main__":
    main()
