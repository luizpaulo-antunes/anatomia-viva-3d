"""MuscleMap surfaces registered to the existing female s1380 anatomy scene."""

from dataclasses import replace
from pathlib import Path

import DracoPy
import numpy as np

from .catalog import Structure
from .zanatomy import _polydata, _simplify_geometry

SOURCE = "https://doi.org/10.5281/zenodo.21929873"
ASSET = Path(__file__).with_name("data") / "female_ct_muscles.npz"
SYSTEM = "Sistema muscular"

# Region, Portuguese name, Latin name, and a gross-anatomy function.
MUSCLES = {
    111: ("Pescoço", "Semiespinal cervical e multífidos", "Musculus semispinalis cervicis et musculi multifidi",
          "Estabilizam, estendem e auxiliam a rotação da coluna cervical."),
    112: ("Pescoço", "Semiespinal da cabeça", "Musculus semispinalis capitis",
          "Estende a cabeça e atua na rotação cervical."),
    113: ("Pescoço", "Esplênio da cabeça", "Musculus splenius capitis",
          "Estende a cabeça e auxilia a inclinação e a rotação para o mesmo lado."),
    114: ("Pescoço", "Esternocleidomastóideo", "Musculus sternocleidomastoideus",
          "Inclina a cabeça para o mesmo lado e roda a face para o lado oposto. Atua na flexão do pescoço."),
    116: ("Dorso", "Trapézio", "Musculus trapezius",
          "Eleva, retrai e roda superiormente a escápula com ações diferentes das suas porções."),
    210: ("Ombro", "Supraespinal", "Musculus supraspinatus",
          "Auxilia a abdução do braço e estabiliza a cabeça do úmero. Integra o manguito rotador."),
    211: ("Ombro", "Subescapular", "Musculus subscapularis",
          "Faz rotação medial do braço e estabiliza a articulação do ombro. Integra o manguito rotador."),
    212: ("Ombro", "Infraespinal", "Musculus infraspinatus",
          "Faz rotação lateral do braço e estabiliza a cabeça do úmero. Integra o manguito rotador."),
    214: ("Ombro", "Deltoide", "Musculus deltoideus",
          "Abduz o braço. Suas porções anterior e posterior também participam da flexão e da extensão."),
    410: ("Dorso", "Romboides", "Musculi rhomboidei",
          "Retraem a escápula e a mantêm junto à parede torácica."),
    613: ("Pelve e coxa", "Tensor da fáscia lata", "Musculus tensor fasciae latae",
          "Participa da flexão, da abdução e da rotação medial do quadril."),
    618: ("Pelve", "Piriforme", "Musculus piriformis",
          "Roda lateralmente o quadril e contribui para abduzir a coxa quando flexionada."),
    619: ("Pelve e coxa", "Pectíneo", "Musculus pectineus",
          "Aduz e auxilia a flexão da coxa."),
    620: ("Pelve", "Obturador interno", "Musculus obturatorius internus",
          "Roda lateralmente o quadril e estabiliza a cabeça do fêmur."),
    621: ("Pelve", "Obturador externo", "Musculus obturatorius externus",
          "Roda lateralmente o quadril e auxilia na sua estabilização."),
    622: ("Pelve", "Gêmeos e quadrado femoral", "Musculi gemelli et musculus quadratus femoris",
          "Contribuem para a rotação lateral e estabilização do quadril."),
}
_ALIASES = {210: "Supraespinhoso · manguito rotador", 211: "Manguito rotador",
            212: "Infraespinhoso · manguito rotador"}


def _load_parts(limit):
    with np.load(ASSET, allow_pickle=False) as pack:
        for key in sorted(pack.files, key=int):
            label = int(key)
            region, name, latin, function = MUSCLES[label // 10]
            side = {1: "esquerdo", 2: "direito"}[label % 10]
            decoded = DracoPy.decode(pack[key].tobytes())
            geometry = _simplify_geometry(decoded.points, decoded.faces, None, limit)
            mesh = _polydata(*geometry, np.eye(4))
            mesh.compute_normals(point_normals=True, cell_normals=False,
                                 consistent_normals=False, inplace=True)
            details = [
                ("Aquisição", "TotalSegmentator v2.0.1 · s1380 · paciente feminina"),
                ("Método", "Segmentação automática MuscleMap v1.4, revisada para o atlas didático."),
                ("Classe", key), ("Fonte do modelo", SOURCE), ("Licença da imagem", "CC BY 4.0"),
            ]
            if label // 10 in _ALIASES:
                details.append(("Sinônimos", _ALIASES[label // 10]))
            yield Structure(
                id=f"female_musclemap_{label}", name=f"{name} — lado {side}",
                latin_name=latin, system=SYSTEM, region=region, description=f"Grupo muscular da região {region.lower()}.",
                function=function, details=tuple(details), anatomical_profile="feminino",
            ), mesh


def add_muscles(atlas, limit):
    meshes = dict(atlas.meshes)
    colors = dict(atlas.colors)
    structures = list(atlas.structures)
    palette = {210: "#d37750", 211: "#a94649", 212: "#bd5753", 214: "#df8568"}
    for item, mesh in _load_parts(limit):
        structures.append(item)
        meshes[item.id] = mesh
        colors[item.id] = palette.get(int(item.id.rsplit("_", 1)[1]) // 10, "#be695b")
    additional = len(structures) - atlas.structure_count
    return replace(
        atlas, structures=tuple(structures), meshes=meshes, colors=colors,
        attribution=atlas.attribution + " MuscleMap Consortium (segmentação muscular automática).",
        coverage_note=atlas.coverage_note + f" Inclui {additional} superfícies musculares adicionais da mesma aquisição.",
    )
