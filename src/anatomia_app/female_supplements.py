"""Selectable female musculoskeletal references, each in its own scene."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .atlas import AtlasModel
from .catalog import Structure
from .study_content import build_study_content
from .zanatomy import _polydata, _simplify_geometry


_DATA = Path(__file__).with_name("data")
_LICENSE = "CC BY 4.0"
_BONEHUB = "https://bonehub.github.io/Educational-Atlas/"
_DENVER = "https://digitalcommons.du.edu/visiblehuman/1/"


def _load_pack(
    filename: str, *, label: str, system: str, source: str, attribution: str,
    revision: str, coverage: str, color: str, max_cells_per_structure: int | None,
) -> AtlasModel:
    meshes = {}
    structures = []
    with np.load(_DATA / filename, allow_pickle=False) as pack:
        for identifier, name, side, english, region in json.loads(pack["catalog"].item()):
            points = pack[identifier]
            triangles = pack[f"{identifier}_triangles"]
            limit = max_cells_per_structure
            if limit and identifier == "female_bonehub_skull_cranial_maxilla":
                # Maintain the orbits, maxilla and nasal cavity of this single large mesh.
                limit = max(limit, 32_000)
            points, triangles, normals = _simplify_geometry(points, triangles, None, limit)
            mesh = _polydata(points, triangles, normals, np.eye(4))
            mesh.compute_normals(point_normals=True, cell_normals=False,
                                 consistent_normals=False, inplace=True)
            meshes[identifier] = mesh
            display_name = f"{name} — lado {side}" if side else name
            if identifier in {"female_bonehub_humerus_right", "female_bonehub_radius_right",
                              "female_bonehub_ulna_right"}:
                display_name += " (parcial no cotovelo)"
            study = build_study_content(name, english, system)
            structures.append(Structure(
                id=identifier, name=display_name, latin_name="Termo latino não associado",
                system=system, description=study.description, function=study.function,
                details=(("Nome na fonte", english), ("Lateralidade", side or "Linha média"),
                         ("Referência", label), ("Fonte geométrica", source),
                         ("Licença desta malha", _LICENSE)),
                region=region, anatomical_profile="feminino",
            ))

    return AtlasModel(
        meshes=meshes, structures=tuple(structures), label=label, version=revision,
        source=source, license_name=_LICENSE, attribution=attribution, revision=revision,
        coverage_note=coverage, colors=dict.fromkeys(meshes, color),
    )


def load_skeleton(max_cells_per_structure: int | None = None) -> AtlasModel:
    return _load_pack(
        "female_bonehub.npz", label="Esqueleto feminino — BoneHub",
        system="Sistema esquelético", source=_BONEHUB,
        attribution="BoneHub, Visible Human Full-Skeleton; Andreassen et al.; NLM Visible Human Project",
        revision="BoneHub c315569", color="#e8dfc8",
        coverage="143 grupos ósseos da referência feminina, da cabeça aos pés. "
                 "Algumas malhas reúnem vários ossos, como as falanges de cada dedo. "
                 "A tomografia da fonte contém apenas parte do cotovelo direito.",
        max_cells_per_structure=max_cells_per_structure,
    )


def load_lower_limb_muscles(max_cells_per_structure: int | None = None) -> AtlasModel:
    return _load_pack(
        "female_denver.npz", label="Músculos femininos — pelve e membros inferiores",
        system="Sistema muscular", source=_DENVER, color="#b9473c",
        attribution="Andreassen et al., University of Denver; adaptação Human-Atlas; NLM Visible Human Project",
        revision="Andreassen 2023 / Human-Atlas 831234c",
        coverage="76 malhas musculares bilaterais da pelve, coxa e perna. A adaptação "
                 "Human-Atlas ajustou grupos de músculos para visualização. "
                 "Esta vista usa apenas as malhas da doadora feminina.",
        max_cells_per_structure=max_cells_per_structure,
    )
