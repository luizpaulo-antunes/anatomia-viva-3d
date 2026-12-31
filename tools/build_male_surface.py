"""Build the two offline skin meshes from the pinned skin-male v1.4 GLB."""

import argparse
from pathlib import Path

import DracoPy
import numpy as np

from anatomia_app.hra_female import _decode_mesh
from anatomia_app.male_surface import ASSET_DIR, SOURCE_GLB, SOURCE_SHA256
from anatomia_app.zanatomy import _read_glb, _simplify_geometry, sha256


def build(path: Path, destination: Path) -> None:
    if sha256(path) != SOURCE_SHA256:
        raise ValueError(f"Esperado o GLB original em {SOURCE_GLB}")
    document, binary = _read_glb(path)
    node, = document["nodes"]
    if node["name"] != "VH_M_skin" or node["extras"]["ontologyid"] != "UBERON:0002097":
        raise ValueError("O arquivo não contém a pele do Visible Human Male")
    points, faces, normals, _ = _decode_mesh(document, binary, node["mesh"])
    destination.mkdir(parents=True, exist_ok=True)
    for label, limit in (("full", None), ("light", 98_304)):
        vertices, indices, point_normals = _simplify_geometry(points, faces, normals, limit)
        # Decimation can discard the source normals. Derive smooth normals
        # from the surviving skin surface, keeping even small features closed.
        if point_normals is None:
            from anatomia_app.zanatomy import _polydata

            mesh = _polydata(vertices, indices, None, np.eye(4))
            point_normals = mesh.compute_normals(cell_normals=False).point_normals
        packed = DracoPy.encode(
            np.ascontiguousarray(vertices, dtype=np.float64),
            np.ascontiguousarray(indices, dtype=np.uint32),
            normals=np.ascontiguousarray(point_normals, dtype=np.float64),
            quantization_bits=18,
            compression_level=7,
        )
        (destination / f"male_skin_{label}.drc").write_bytes(packed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help=SOURCE_GLB)
    parser.add_argument("--output", type=Path, default=ASSET_DIR)
    args = parser.parse_args()
    build(args.source, args.output)
