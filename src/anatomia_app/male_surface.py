"""Standalone exterior from the HRA Visible Human Male reference."""

from pathlib import Path

import DracoPy

from .atlas import AtlasModel
from .catalog import Structure
from .zanatomy import GLTF_TO_APP, _polydata


SOURCE = "https://doi.org/10.48539/HBM953.DCMN.563"
SOURCE_GLB = "https://cdn.humanatlas.io/digital-objects/ref-organ/skin-male/v1.4/assets/3d-vh-m-skin.glb"
SOURCE_SHA256 = "4764602f0866fbdad19382e7f12ba148ee33141677153b556f7238116bc33c2a"
VERSION = "skin-male v1.4"
ATTRIBUTION = "Kristen Browne e Heidi Schlehlein · NIH/HuBMAP Human Reference Atlas"
LICENSE = "Creative Commons Atribuição 4.0 Internacional (CC BY 4.0)"
ASSET_DIR = Path(__file__).with_name("data")


def load_atlas(max_cells_per_structure: int | None = None) -> AtlasModel:
    level = "full" if max_cells_per_structure is None else "light"
    geometry = DracoPy.decode((ASSET_DIR / f"male_skin_{level}.drc").read_bytes())
    skin = _polydata(geometry.points, geometry.faces, geometry.normals, GLTF_TO_APP)
    structure = Structure(
        id="hra_m_skin",
        name="Pele do corpo",
        latin_name="Cutis",
        system="Sistema tegumentar",
        description="Superfície externa do corpo masculino, segmentada a partir do Visible Human Male.",
        function="A pele participa da proteção, da sensibilidade e da regulação da temperatura corporal.",
        details=(
            ("Modelo anatômico", "Masculino — Visible Human Male"),
            ("Identificador ontológico", "UBERON:0002097"),
            ("Revisão HRA", VERSION),
            ("Autoria", ATTRIBUTION),
            ("Licença", LICENSE),
        ),
        region="Corpo inteiro",
        anatomical_profile="masculino",
        is_body_surface=True,
    )
    return AtlasModel(
        meshes={structure.id: skin},
        structures=(structure,),
        label="Masculino · superfície HRA",
        version=VERSION,
        source=SOURCE,
        license_name=LICENSE,
        attribution=ATTRIBUTION,
        revision=VERSION,
        coverage_note="Vista independente da superfície corporal do Visible Human Male. "
        "O atlas interno Z-Anatomy tem pose e coordenadas próprias.",
        colors={structure.id: "#c9987a"},
    )
