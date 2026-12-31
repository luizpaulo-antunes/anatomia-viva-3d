"""Resample the public NLM Visible Human Female CT into a compact educational volume.

Requires numpy and Pillow. The individual acquisition headers supply the original
in-plane geometry. Numbered PNGs progress head to foot in 1-mm steps; scanner
table-coordinate S resets between stations and is not a whole-body slice index.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image

ROOT = "https://data.lhncbc.nlm.nih.gov/public/Visible-Human/Female-Images/PNG_format/radiological"
WHOLE_BODY = range(1001, 2735, 4)
HEAD = range(1001, 1226)


def fetch(url, path):
    if not path.exists():
        partial = path.with_suffix(".part")
        subprocess.run(["curl", "-fsSL", "--http1.1", "--retry", "4", "--retry-all-errors", "--max-time", "60", url, "-o", str(partial)], check=True)
        partial.replace(path)
    return path


def read_plane(cache, index, grid_mm, grid_count):
    png = f"cvf{index}f.png"
    header = f"c_vf{index}.txt"
    image_path = fetch(f"{ROOT}/normalCT/{png}", cache / png)
    text = fetch(f"{ROOT}/normalCTHeaders/{header}", cache / header).read_text(encoding="latin1")
    fields = {key.rstrip(". "): val.strip() for line in text.splitlines() if ":" in line
              for key, val in [line.split(":", 1)]}
    # The feet-first station reverses its reported slice normal. Its in-plane
    # R/A directions and head-to-foot filename sequence are preserved.
    normal = [float(fields[f"Normal {axis} coord"]) for axis in "RAS"]
    if not fields["Patient Sex"].startswith("2") or normal[:2] != [0, 0] or abs(normal[2]) != 1:
        raise ValueError(f"Unexpected acquisition: {index}")
    pixel = float(fields["Image pixel size - X"])
    left = -float(fields["R Coord of Top Left Hand Corner"])
    posterior = -float(fields["A Coord of Top Left Hand Corner"])
    assert float(fields["Image pixel size - Y"]) == pixel
    assert float(fields["R Coord of Top Right Hand Corner"]) < -left
    assert float(fields["A Coord of Bottom Right Hand Corner"]) < -posterior
    with Image.open(image_path) as img:
        source = img.convert("F")
        # PIL maps output pixel centres through this inverse affine.
        scale = grid_mm / pixel
        start = -grid_count * grid_mm / 2
        image = source.transform((grid_count, grid_count), Image.Transform.AFFINE,
            (scale, 0, (start-left)/pixel, 0, scale, (start-posterior)/pixel),
            Image.Resampling.BILINEAR, fillcolor=0)
        return np.clip(np.asarray(image) - 1024, -1024, 3071).round().astype(np.int16).T


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--head", action="store_true", help="Preserve 1-mm spacing through the head and face")
    args = parser.parse_args()
    indices, step, size = (HEAD, 1., 256) if args.head else (WHOLE_BODY, 2.5, 192)
    args.cache.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        planes = list(pool.map(lambda index: read_plane(args.cache, index, step, size), indices))
    hu = np.stack(planes[::-1], axis=2)
    # Keep both products registered to the same LPS frame and feet-first array.
    xy_first = -step * (size - 1) / 2000
    z_first = (WHOLE_BODY[-1] - indices[-1]) / 1000
    np.savez_compressed(args.output, hu=hu, origin_m=np.array([xy_first, xy_first, z_first]),
                        spacing_m=np.array([step, step, indices.step]) / 1000)
    print(hu.shape, args.output.stat().st_size)


if __name__ == "__main__":
    main()
