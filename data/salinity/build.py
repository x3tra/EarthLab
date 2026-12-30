"""Extract the planner's area from Wang et al.'s published 2024 ECe raster."""

import argparse
import hashlib
from pathlib import Path

import rasterio
from rasterio.windows import from_bounds

URL = "https://zenodo.org/records/16430116/files/ECe_2024.tif"
OUTPUT = Path(__file__).with_name("ece-2024-central-asia.tif")
PUBLISHED_MD5 = "50226f6b71ad9355c92fd038ea6e6a7f"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Published ECe_2024.tif")
    args = parser.parse_args()
    with args.source.open("rb") as stream:
        if hashlib.file_digest(stream, lambda: hashlib.md5(usedforsecurity=False)).hexdigest() != PUBLISHED_MD5:
            parser.error("Source checksum does not match the published 2024 GeoTIFF.")
    with rasterio.open(args.source) as source:
        approximate = from_bounds(55, 37, 74, 46, source.transform)
        # The planner envelope already aligns with the global 30 arc-second grid.
        window = approximate.round_offsets().round_lengths()
        profile = source.profile | {
            "height": int(window.height),
            "width": int(window.width),
            "transform": source.window_transform(window),
            "tiled": True,
            "blockxsize": 256,
            "blockysize": 256,
        }
        pixels = source.read(1, window=window)
        with rasterio.open(OUTPUT, "w", **profile) as output:
            output.write(pixels, 1)
            output.update_tags(source=URL, year="2024", scale="0.001", depth_cm="0-30")


if __name__ == "__main__":
    main()
