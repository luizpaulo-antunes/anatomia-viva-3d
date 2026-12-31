"""Build the offline LPS surfaces and CT sections from TotalSegmentator subject s1380.

Build-only dependency: nibabel. Source files, original voxel grid and license are
documented in THIRD_PARTY_LICENSES.md. Only the named subject archive is accepted.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import zipfile

import DracoPy
import nibabel as nib
import numpy as np
import pyvista as pv


SOURCE_SHA256 = "081e81cabe1c6ecf8aa466f81ebb0f791701649003ade1eaff0a0d8c384f4afe"
RAS_TO_LPS_METRES = np.diag([-0.001, -0.001, 0.001])
ASSET_DIR = Path(__file__).resolve().parents[1] / "src/anatomia_app/data"


def read_image(archive, member):
    image = nib.Nifti1Image.from_bytes(gzip.decompress(archive.read(member)))
    if not np.allclose(image.affine[:3, :3], 1.5 * np.eye(3)) or image.shape != (320, 320, 543):
        raise ValueError(f"Grade NIfTI inesperada: {member}")
    return image


def write_sections(image, output):
    # Average 2x2x2 blocks; retain physical HU, not a fixed window. Remove the
    # final odd axial slice. Export only image samples and physical coordinates.
    raw = np.asanyarray(image.dataobj)
    data = raw[:, :, :542].reshape(160, 2, 160, 2, 271, 2).mean((1, 3, 5))
    sections = np.rint(data[::-1, ::-1, :]).astype(np.int16)
    first = nib.affines.apply_affine(image.affine, [318.5, 318.5, 0.5])
    np.savez_compressed(output, hu=sections, spacing_m=np.full(3, 0.003),
                        origin_m=RAS_TO_LPS_METRES @ first)


def surface(image):
    mask = np.asanyarray(image.dataobj)
    if not np.any(mask):
        return None
    # Limit the VTK image to the occupied bounding box. One background voxel
    # closes cut planes where the acquisition stops within an organ.
    occupied = np.nonzero(mask)
    lo = np.array([axis.min() for axis in occupied])
    hi = np.array([axis.max() + 1 for axis in occupied])
    truncated = bool(np.any(lo == 0) or np.any(hi == mask.shape))
    crop = tuple(slice(int(a), int(b)) for a, b in zip(lo, hi))
    padded = np.pad(mask[crop].astype(np.uint8), 1)
    grid = pv.ImageData(dimensions=padded.shape, spacing=(1.5, 1.5, 1.5),
                        origin=nib.affines.apply_affine(image.affine, lo - 1))
    grid.point_data["mask"] = padded.ravel(order="F")
    mesh = grid.contour([0.5], scalars="mask", method="flying_edges")
    mesh = mesh.smooth_taubin(n_iter=12, pass_band=0.2, normalize_coordinates=True)
    if mesh.n_cells > 12_000:
        mesh = mesh.decimate(1 - 12_000 / mesh.n_cells, volume_preservation=True)
    points = np.asarray(mesh.points, dtype=np.float64) @ RAS_TO_LPS_METRES
    faces = mesh.regular_faces.astype(np.int32)
    draco = DracoPy.encode(points, faces, quantization_bits=16)
    return np.frombuffer(draco, dtype=np.uint8), truncated


def build(source, output):
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("A soma de verificação não corresponde ao caso feminino s1380.")
    output.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(source) as archive:
        ct = read_image(archive, "s1380/ct.nii.gz")
        write_sections(ct, output / "female_ct_sections.npz")
        arrays = {}
        cropped = []
        for member in sorted(archive.namelist()):
            if "/segmentations/" not in member or not member.endswith(".nii.gz"):
                continue
            key = Path(member).name.removesuffix(".nii.gz")
            if key in {"prostate", "kidney_cyst_left", "kidney_cyst_right"}:
                continue
            image = read_image(archive, member)
            if not np.allclose(ct.affine, image.affine):
                raise ValueError(f"Máscara fora do referencial da tomografia: {key}")
            result = surface(image)
            if result is not None:
                arrays[key], truncated = result
                if truncated:
                    cropped.append(key)
        arrays["truncated_labels"] = np.array(json.dumps(cropped))
        np.savez(output / "female_ct_surfaces.npz", **arrays)
        print(f"{len(arrays) - 1} superfícies, {len(cropped)} no limite da aquisição")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=ASSET_DIR)
    args = parser.parse_args()
    build(args.source, args.output)
