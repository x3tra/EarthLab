"""Rebuild regional GAEZ windows from the pilot's pinned FAO source files."""

import hashlib
import json
from pathlib import Path

import rasterio
import requests
from rasterio.windows import Window

HERE = Path(__file__).resolve().parent


def build():
    reference = json.loads(
        (HERE.parents[1] / "pilot/urgench-example.json").read_text()
    )["gaez"]
    layers = {}
    for crop, row in reference["layers"].items():
        response = requests.get(row["source"], timeout=45)
        response.raise_for_status()
        if hashlib.sha256(response.content).hexdigest() != row["source_sha256"]:
            raise ValueError(f"Unexpected source for {crop}")
        path = HERE / row["source"].split("/")[-1]
        with rasterio.MemoryFile(response.content) as source, source.open() as ds:
            top, left = ds.index(54, 47)
            bottom, right = ds.index(75, 36)
            window = Window(left, top, right - left, bottom - top)
            data = ds.read(1, window=window)
            with rasterio.open(
                path,
                "w",
                driver="GTiff",
                count=1,
                crs=ds.crs,
                width=window.width,
                height=window.height,
                transform=ds.window_transform(window),
                dtype=data.dtype,
                nodata=ds.nodata,
                compress="deflate",
            ) as output:
                output.write(data, 1)
        layers[crop] = {
            "crop": row["crop"],
            "file": path.name,
            "download_url": row["source"],
            "source_sha256": row["source_sha256"],
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    (HERE / "index.json").write_text(
        json.dumps({"scenario": reference["scenario"], "layers": layers}, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    build()
