"""In-situ optical tracings of nerves in one female REVA dissection."""

from pathlib import Path

import numpy as np
import pyvista as pv

from .atlas import AtlasModel
from .catalog import Structure


SOURCE = "https://doi.org/10.26275/40qf-1rhi"
VERSION = "REVA 543 v1"
ASSET = Path(__file__).with_name("data") / "female_reva_sr042.npz"
ATTRIBUTION = "Noa B. Nuzov e colaboradores · REVA, Case Western Reserve University e Duke University"
LICENSE = "Creative Commons Atribuição 4.0 Internacional (CC BY 4.0)"

# Keys match the published CSV stems, including the source's repeat-tracing labels.
_PAIRED_TRACES = (
    ("cervical-thoracic-vagus-nerve", "Nervo vago, porção cervicotorácica", "Pescoço e tórax"),
    ("C2-spinal-nerve", "Nervo espinal C2", "Pescoço"),
    ("ansa-cervicalis", "Alça cervical", "Pescoço"),
    ("carotid-sinus-nerve", "Nervo do seio carotídeo", "Pescoço"),
    ("cervical-sympathetic-trunk", "Tronco simpático cervical", "Pescoço"),
    ("glossopharyngeal-nerve", "Nervo glossofaríngeo", "Pescoço"),
    ("hypoglossal-nerve", "Nervo hipoglosso", "Pescoço"),
    ("inferior-root-of-ansa-cervicalis", "Raiz inferior da alça cervical", "Pescoço"),
    ("recurrent-laryngeal-nerve-trial2", "Nervo laríngeo recorrente", "Pescoço e tórax"),
    ("spinal-accessory-nerve", "Nervo acessório, parte espinal", "Pescoço"),
    ("superior-cervical-ganglion", "Gânglio cervical superior, trajeto registrado", "Pescoço"),
    ("superior-laryngeal-nerve-trial2", "Nervo laríngeo superior", "Pescoço"),
    ("superior-root-of-ansa-cervicalis", "Raiz superior da alça cervical", "Pescoço"),
)


def trace_catalog() -> dict[str, tuple[str, str]]:
    catalog = {
        f"{prefix}-{key}": (f"{label} — lado {side}", region)
        for key, label, region in _PAIRED_TRACES
        for prefix, side in (("left", "esquerdo"), ("right", "direito"))
    }
    catalog.update({
        "left-C3-spinal-nerve": ("Nervo espinal C3 — lado esquerdo", "Pescoço"),
        "right-pharyngeal-branch-trial2": ("Ramo faríngeo — lado direito", "Pescoço"),
        "anterior-esophageal-plexus-trunk": ("Tronco anterior do plexo esofágico", "Tórax"),
    })
    for key, label, letters, region in (
        ("posterior-esophageal-plexus-trunk", "Tronco posterior do plexo esofágico", "AB", "Tórax"),
        ("esophageal-plexus-cardiopulmonary-branch", "Ramo cardiopulmonar do plexo esofágico", "ABCDEF", "Tórax"),
        ("gastric-branch-of-anterior-trunk", "Ramo gástrico do tronco anterior", "ABCD", "Abdome"),
        ("hepatic-branch-of-anterior-trunk", "Ramo hepático do tronco anterior", "ABC", "Abdome"),
    ):
        for letter in letters:
            catalog[f"{key}-{letter}"] = (f"{label} {letter}", region)
    return catalog


def load_atlas(max_cells_per_structure: int | None = None) -> AtlasModel:
    meshes = {}
    structures = []
    colors = {}
    with np.load(ASSET, allow_pickle=False) as coordinates:
        for key, (label, region) in trace_catalog().items():
            # The dataset uses LPS (left, posterior, superior), in millimetres.
            # These axes already match the app's view convention. Preserve every sample.
            points = coordinates[key] * 0.001
            path = pv.PolyData()
            path.points = points
            path.lines = np.r_[len(points), np.arange(len(points))]
            mesh = path.tube(radius=0.00085, n_sides=8 if max_cells_per_structure else 14).triangulate()
            identifier = f"reva_f_sr042_{key}"
            meshes[identifier] = mesh
            colors[identifier] = "#edcb6b"
            structures.append(Structure(
                id=identifier,
                name=label,
                latin_name="",
                system="Sistema nervoso",
                description=f"Traçado in situ de {label.lower()}, obtido por digitalização óptica durante a dissecção.",
                function="Permite acompanhar a posição e a extensão do segmento registrado.",
                details=(
                    ("Arquivo de origem", f"{key}.csv"),
                    ("Método", "Coordenadas suavizadas pela equipe REVA, em milímetros no referencial LPS."),
                    ("Espessura na tela", "Raio gráfico uniforme; o calibre do nervo não foi medido por este traçado."),
                    ("Fonte", SOURCE),
                ),
                region=region,
                anatomical_profile="feminino",
            ))
    return AtlasModel(
        meshes=meshes, structures=tuple(structures), label="Feminino · nervos periféricos REVA",
        version=VERSION, source=SOURCE, license_name=LICENSE, attribution=ATTRIBUTION,
        revision=VERSION, colors=colors,
        coverage_note=f"{len(structures)} trajetos selecionados de uma única dissecção feminina. "
        "Os segmentos mostram a extensão digitalizada do nervo vago, de ramos e de nervos vizinhos. "
        "A espessura é ilustrativa e a vista usa as coordenadas próprias da dissecção.",
    )
