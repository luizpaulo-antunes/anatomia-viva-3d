"""Extract the female mouth and intervertebral discs from HRA united-female v1.10.

Input: https://cdn.humanatlas.io/digital-objects/ref-organ/united-female/v1.10/assets/3d-vh-f-united.glb
Coordinates stay in the published whole-body frame. No registration is fitted.
"""

import argparse
import json
from pathlib import Path

import numpy as np

from anatomia_app.hra_female import _decode_mesh, _source_label
from anatomia_app.hra_female_supplement import ASSET, SOURCE_SHA256
from anatomia_app.zanatomy import GLTF_TO_APP, _read_glb, _simplify_geometry, _world_matrices, sha256


def extract(source: Path, output: Path) -> None:
    if sha256(source) != SOURCE_SHA256:
        raise ValueError("Revisão inesperada do HRA united-female v1.10")
    document, binary = _read_glb(source)
    matrices = _world_matrices(document)
    arrays = {}
    catalog = []
    for index, node in enumerate(document["nodes"]):
        attrs = node.get("extras", {})
        group = attrs.get("anatomical_structure_of")
        if "mesh" not in node or group not in ("#VHFMouth", "#VHFIntervertebralDisk"):
            continue
        if attrs.get("source_spatial_entity") != "#VHFemaleOrgans":
            raise ValueError("Estrutura fora do referencial feminino esperado")
        points, triangles, normals, color = _decode_mesh(document, binary, node["mesh"])
        # Keep detailed teeth/papillae while bounding the offline bundle.
        points, triangles, _ = _simplify_geometry(points, triangles, normals, 25_000)
        matrix = GLTF_TO_APP @ matrices[index]
        points = points @ matrix[:3, :3].T + matrix[:3, 3]
        key = node["name"]
        arrays[key + "_p"] = points.astype(np.float32)
        arrays[key + "_t"] = triangles.astype(np.int32)
        catalog.append({
            "node": key, "group": group, "color": color,
            "english": _source_label(node), "ontology": attrs["ontologyid"],
        })
    counts = [sum(item["group"] == group for item in catalog) for group in ("#VHFMouth", "#VHFIntervertebralDisk")]
    if counts != [21, 48]:
        raise ValueError(f"Catálogo incompatível: {counts}")
    arrays["catalog"] = np.asarray(json.dumps(catalog, ensure_ascii=False))
    output.parent.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(output, **arrays)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=ASSET)
    args = parser.parse_args()
    extract(args.source, args.output)
