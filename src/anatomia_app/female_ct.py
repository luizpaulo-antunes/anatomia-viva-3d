"""Tomografia e superfícies anatômicas da mesma aquisição feminina s1380."""

from __future__ import annotations

import json
from pathlib import Path

import DracoPy
import numpy as np

from .atlas import AtlasModel
from .catalog import Structure
from .zanatomy import _polydata, _simplify_geometry


_DATA = Path(__file__).with_name("data")
SOURCE = "https://doi.org/10.5281/zenodo.10047292"
LABEL = "Tomografia feminina — TotalSegmentator"
LICENSE = "CC BY 4.0"
_CASE = "TotalSegmentator v2.0.1 · s1380"
_BONE = "Sistema esquelético"
_MUSCLE = "Sistema muscular"
_VISCERA = "Órgãos e vísceras"
_NERVE = "Sistema nervoso"
_CARDIO = "Sistema cardiovascular"
_LYMPH = "Sistema linfático"
_COLORS = {_BONE: "#e9d9b4", _MUSCLE: "#b95345", _VISCERA: "#cb9575",
           _NERVE: "#e6c66f", _CARDIO: "#b9474b", _LYMPH: "#9a6487"}
_VEINS = {"brachiocephalic_vein", "iliac_vena", "inferior_vena_cava", "superior_vena_cava",
          "portal_vein_and_splenic_vein"}
# Nome, sistema, região e função. Cada chave corresponde diretamente a uma classe da fonte.
_PARTS = {
    "adrenal_gland": ("Glândula suprarrenal", _VISCERA, "Abdome", "Secreta hormônios esteroides e catecolaminas."),
    "aorta": ("Aorta", _CARDIO, "Tórax e abdome", "Distribui o sangue do ventrículo esquerdo à circulação sistêmica."),
    "atrial_appendage": ("Aurícula", _CARDIO, "Tórax", "Amplia a capacidade do átrio esquerdo."),
    "autochthon": ("Musculatura intrínseca do dorso", _MUSCLE, "Dorso", "Estabiliza e movimenta a coluna vertebral."),
    "brachiocephalic_trunk": ("Tronco braquiocefálico", _CARDIO, "Tórax", "Conduz sangue à artéria carótida comum direita e à artéria subclávia direita."),
    "brachiocephalic_vein": ("Veia braquiocefálica", _CARDIO, "Tórax", "Conduz sangue da cabeça, do pescoço e do membro superior à veia cava superior."),
    "brain": ("Encéfalo", _NERVE, "Cabeça", "Integra informação sensorial, motora, cognitiva e autonômica."),
    "clavicula": ("Clavícula", _BONE, "Ombro", "Une a escápula ao esterno e sustenta a cintura escapular."),
    "colon": ("Cólon", _VISCERA, "Abdome e pelve", "Absorve água e eletrólitos e transporta o conteúdo intestinal."),
    "common_carotid_artery": ("Artéria carótida comum", _CARDIO, "Pescoço", "Leva sangue aos territórios das artérias carótidas interna e externa."),
    "costal_cartilages": ("Cartilagens costais", _BONE, "Tórax", "Conferem elasticidade à parede torácica e prolongam as costelas anteriormente."),
    "duodenum": ("Duodeno", _VISCERA, "Abdome", "Recebe quimo, bile e secreções pancreáticas durante a digestão."),
    "esophagus": ("Esôfago", _VISCERA, "Pescoço, tórax e abdome", "Transporta o bolo alimentar da faringe ao estômago."),
    "femur": ("Fêmur", _BONE, "Coxa", "Transmite carga entre o quadril e o joelho."),
    "gluteus_maximus": ("Glúteo máximo", _MUSCLE, "Quadril", "Estende o quadril e auxilia a rotação lateral da coxa."),
    "gluteus_medius": ("Glúteo médio", _MUSCLE, "Quadril", "Abduz a coxa e estabiliza a pelve durante o apoio em uma perna."),
    "gluteus_minimus": ("Glúteo mínimo", _MUSCLE, "Quadril", "Auxilia a abdução do quadril e a estabilização da pelve."),
    "heart": ("Coração", _CARDIO, "Tórax", "Impulsiona o sangue pelas circulações pulmonar e sistêmica."),
    "hip": ("Osso do quadril", _BONE, "Pelve", "Forma o acetábulo e transfere carga do tronco ao membro inferior."),
    "humerus": ("Úmero", _BONE, "Braço", "Conecta o ombro ao cotovelo e serve de alavanca para os músculos do braço."),
    "iliac_artery": ("Artéria ilíaca", _CARDIO, "Pelve", "Distribui sangue para a pelve e o membro inferior."),
    "iliac_vena": ("Veia ilíaca", _CARDIO, "Pelve", "Retorna sangue da pelve e do membro inferior à circulação central."),
    "iliopsoas": ("Iliopsoas", _MUSCLE, "Abdome, pelve e quadril", "Flexiona o quadril e ajuda a estabilizar a coluna lombar."),
    "inferior_vena_cava": ("Veia cava inferior", _CARDIO, "Abdome e tórax", "Retorna sangue da porção inferior do corpo ao átrio direito."),
    "kidney": ("Rim", _VISCERA, "Abdome", "Filtra o plasma e regula o equilíbrio de água, eletrólitos e ácido-base."),
    "liver": ("Fígado", _VISCERA, "Abdome", "Metaboliza nutrientes, sintetiza proteínas plasmáticas e produz bile."),
    "lung_lower_lobe": ("Lobo inferior do pulmão", _VISCERA, "Tórax", "Participa da ventilação e das trocas gasosas."),
    "lung_middle_lobe": ("Lobo médio do pulmão", _VISCERA, "Tórax", "Participa da ventilação e das trocas gasosas."),
    "lung_upper_lobe": ("Lobo superior do pulmão", _VISCERA, "Tórax", "Participa da ventilação e das trocas gasosas."),
    "pancreas": ("Pâncreas", _VISCERA, "Abdome", "Produz enzimas digestivas e hormônios que regulam a glicemia."),
    "portal_vein_and_splenic_vein": ("Veia porta e veia esplênica", _CARDIO, "Abdome", "Conduzem sangue venoso do território esplâncnico em direção ao fígado."),
    "pulmonary_vein": ("Veias pulmonares", _CARDIO, "Tórax", "Retornam sangue oxigenado dos pulmões ao átrio esquerdo."),
    "sacrum": ("Sacro", _BONE, "Pelve", "Transfere o peso da coluna para os ossos do quadril."),
    "scapula": ("Escápula", _BONE, "Ombro", "Articula-se com a clavícula e o úmero e orienta os movimentos do ombro."),
    "skull": ("Crânio", _BONE, "Cabeça", "Protege o encéfalo e sustenta as estruturas da face."),
    "small_bowel": ("Intestino delgado", _VISCERA, "Abdome e pelve", "Digere alimentos e absorve nutrientes."),
    "spinal_cord": ("Medula espinal", _NERVE, "Coluna vertebral", "Conduz sinais entre o encéfalo e o corpo e integra reflexos espinais."),
    "spleen": ("Baço", _LYMPH, "Abdome", "Filtra o sangue e participa das respostas imunes."),
    "sternum": ("Esterno", _BONE, "Tórax", "Protege estruturas do mediastino e se articula com as clavículas e as cartilagens costais."),
    "stomach": ("Estômago", _VISCERA, "Abdome", "Armazena e mistura os alimentos para iniciar sua digestão gástrica."),
    "subclavian_artery": ("Artéria subclávia", _CARDIO, "Pescoço e ombro", "Fornece sangue ao membro superior e a ramos no pescoço e no tórax."),
    "superior_vena_cava": ("Veia cava superior", _CARDIO, "Tórax", "Retorna sangue da porção superior do corpo ao átrio direito."),
    "thyroid_gland": ("Tireoide", _VISCERA, "Pescoço", "Produz hormônios tireoidianos que regulam o metabolismo."),
    "trachea": ("Traqueia", _VISCERA, "Pescoço e tórax", "Conduz ar da laringe aos brônquios principais."),
    "urinary_bladder": ("Bexiga urinária", _VISCERA, "Pelve", "Armazena a urina antes da micção."),
}


def _catalog_entry(key):
    if key.startswith("rib_"):
        _, side, number = key.split("_")
        side_name = {"left": "esquerdo", "right": "direito"}[side]
        return (f"{number}ª costela — lado {side_name}", _BONE, "Tórax",
                "Protege as vísceras torácicas e participa da mecânica respiratória.", _COLORS[_BONE])
    if key.startswith("vertebrae_"):
        level = key.removeprefix("vertebrae_")
        region = {"C": "cervical", "T": "torácica", "L": "lombar", "S": "sacral"}[level[0]]
        return (f"Vértebra {region} {level}", _BONE, f"Coluna {region}",
                "Integra a coluna vertebral e delimita o canal vertebral.", _COLORS[_BONE])

    stem, _, suffix = key.rpartition("_")
    side = {"left": "esquerdo", "right": "direito"}.get(suffix)
    stem = stem if side else key
    name, system, region, function = _PARTS[stem]
    if side:
        name += f" — lado {side}"
    color = "#678bbc" if stem in _VEINS else _COLORS[system]
    return name, system, region, function, color


def load_atlas(max_cells_per_structure: int | None = None) -> AtlasModel:
    meshes, structures, colors = {}, [], {}
    with np.load(_DATA / "female_ct_surfaces.npz", allow_pickle=False) as pack:
        truncated = set(json.loads(pack["truncated_labels"].item()))
        for key in pack.files:
            if key == "truncated_labels":
                continue
            decoded = DracoPy.decode(pack[key].tobytes())
            geometry = _simplify_geometry(decoded.points, decoded.faces, None, max_cells_per_structure)
            mesh = _polydata(*geometry, np.eye(4))
            mesh.compute_normals(point_normals=True, cell_normals=False,
                                 consistent_normals=False, inplace=True)
            identifier = f"female_ct_{key}"
            name, system, region, function, color = _catalog_entry(key)
            details = [("Máscara original", key), ("Aquisição", _CASE),
                       ("Fonte geométrica", SOURCE), ("Licença", LICENSE)]
            if key in truncated:
                name += " (porção proximal)"
                details.append(("Limite do exame", "A aquisição termina na coxa proximal."))
            structures.append(Structure(
                id=identifier, name=name, latin_name="", system=system, region=region,
                description=f"Superfície segmentada na tomografia feminina s1380. Região anatômica: {region.lower()}.",
                function=function, details=tuple(details), anatomical_profile="feminino",
            ))
            meshes[identifier] = mesh
            colors[identifier] = color

    return AtlasModel(
        meshes=meshes, structures=tuple(structures), label=LABEL, version="2.0.1",
        source=SOURCE, license_name=LICENSE, attribution="Jakob Wasserthal e colaboradores, TotalSegmentator.",
        revision=_CASE, colors=colors,
        coverage_note="113 estruturas segmentadas no mesmo exame, da cabeça à porção proximal das coxas. "
                      "Os contornos das vísceras, dos vasos, dos músculos e dos ossos seguem a posição da paciente na TC.",
    )
