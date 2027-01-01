"""Export approved native-frame MuscleMap s1380 classes as offline surfaces.

The input contains the MuscleMap v1.4 label IDs on the grid of s1380/ct.nii.gz.
Run the model before building the meshes. Select classes after reviewing their
contours; --labels explicitly lists the retained IDs because scan coverage
does not support every one of the model's 113 labels.
"""
import argparse
from pathlib import Path
import zipfile

import nibabel as nib
import numpy as np
from scipy import ndimage

from build_female_ct import read_image, surface
from anatomia_app.female_ct_muscles import ASSET, MUSCLES


def build(mask_path, source, labels, output):
    mask = nib.load(mask_path)
    with zipfile.ZipFile(source) as archive:
        ct = read_image(archive, "s1380/ct.nii.gz")
        bones = np.zeros(ct.shape, dtype=bool)
        names = ("scapula_", "clavicula_", "humerus_", "hip_", "femur_",
                 "vertebrae_", "rib_", "skull.", "sacrum.", "sternum.")
        for member in archive.namelist():
            if "/segmentations/" in member and Path(member).name.startswith(names):
                bone = read_image(archive, member)
                bones |= np.asanyarray(bone.dataobj) != 0
    if mask.shape != ct.shape or not np.allclose(mask.affine, ct.affine, atol=1e-5):
        raise ValueError("A segmentação precisa estar na grade original da aquisição s1380.")
    label_map = np.asanyarray(mask.dataobj)
    arrays = {}
    for label in labels:
        if label // 10 not in MUSCLES or label % 10 not in (1, 2):
            raise ValueError(f"Classe sem descrição anatômica: {label}")
        voxels = np.nonzero(label_map == label)
        if not voxels[0].size:
            raise ValueError(f"Classe vazia: {label}")
        lo = np.array([axis.min() for axis in voxels])
        hi = np.array([axis.max() + 1 for axis in voxels])
        crop = tuple(slice(a, b) for a, b in zip(lo, hi))
        groups, count = ndimage.label((label_map[crop] == label) & ~bones[crop])
        if not count:
            raise ValueError(f"Classe sem superfície conectada: {label}")
        size = np.bincount(groups.ravel())[1:]
        connected = groups == (1 + size.argmax())
        cleaned = np.zeros(mask.shape, dtype=np.uint8)
        cleaned[crop] = ndimage.binary_fill_holes(connected)
        arrays[str(label)], truncated = surface(nib.Nifti1Image(cleaned, ct.affine))
        print(label, int(connected.sum()), "limite da aquisição" if truncated else "", flush=True)
    np.savez(output, **arrays)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mask", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("--labels", nargs="+", type=int, required=True)
    parser.add_argument("--output", type=Path, default=ASSET)
    args = parser.parse_args()
    build(args.mask, args.source, args.labels, args.output)
