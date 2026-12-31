"""Native-space HRA female v1.10 additions to the v1.5 body."""

import json
from pathlib import Path

import numpy as np

from .catalog import Structure
from .zanatomy import _polydata, _simplify_geometry


SOURCE_SHA256 = "95f0c3d2f918582608692ca1139e8bdb18c147a16470e9ee9af8b276bd77c422"
ASSET = Path(__file__).with_name("data") / "hra_female_supplement.npz"
STRUCTURE_COUNT = 69

ORAL_NAMES = {
    "buccal_mucosa": "Mucosa bucal",
    "circumvallate_papillae": "Papilas valadas",
    "dorsal_tongue": "Dorso da língua",
    "frenulum_of_lower_lip": "Frênulo do lábio inferior",
    "frenulum_of_upper_lip": "Frênulo do lábio superior",
    "fungiform_papillae": "Papilas fungiformes",
    "gingiva_of_lower_jaw": "Gengiva mandibular",
    "ginviva_of_upper_jaw": "Gengiva maxilar",
    "hard_palate": "Palato duro",
    "mouth_floor": "Assoalho da boca",
    "mucosa_of_soft_palate": "Mucosa do palato mole",
    "parotid_gland": "Glândula parótida",
    "posterior_part_of_tongue": "Parte posterior da língua",
    "set_of_lower_jaw_teeth": "Dentes da arcada inferior",
    "set_of_upper_jaw_teeth": "Dentes da arcada superior",
    "sublingual_gland": "Glândula sublingual",
    "submandibular_gland": "Glândula submandibular",
    "ventral_tongue": "Face inferior da língua",
}

ORAL_FUNCTIONS = {
    "buccal_mucosa": "Reveste a face interna das bochechas e protege o tecido subjacente durante a mastigação.",
    "circumvallate_papillae": "Abrigam botões gustativos nas paredes dos sulcos que circundam essas papilas.",
    "dorsal_tongue": "A face superior da língua participa da manipulação dos alimentos e abriga papilas linguais.",
    "frenulum_of_lower_lip": "Une a mucosa do lábio inferior à gengiva e limita o deslocamento do lábio.",
    "frenulum_of_upper_lip": "Une a mucosa do lábio superior à gengiva e limita o deslocamento do lábio.",
    "fungiform_papillae": "Situam-se no dorso da língua e podem conter botões gustativos.",
    "gingiva_of_lower_jaw": "Reveste o processo alveolar da mandíbula e forma um selo ao redor dos dentes inferiores.",
    "ginviva_of_upper_jaw": "Reveste o processo alveolar da maxila e forma um selo ao redor dos dentes superiores.",
    "hard_palate": "Separa as cavidades oral e nasal e oferece apoio à língua durante a mastigação e a fala.",
    "mouth_floor": "Sustenta a língua e está em relação com as glândulas sublinguais e seus ductos.",
    "mucosa_of_soft_palate": "Reveste o palato mole, que participa do fechamento da nasofaringe na deglutição.",
    "parotid_gland": "Produz saliva predominantemente serosa e a encaminha à cavidade oral pelo ducto parotídeo.",
    "posterior_part_of_tongue": "Ajuda a conduzir o bolo alimentar para a faringe durante a deglutição.",
    "set_of_lower_jaw_teeth": "Trabalha com a arcada superior para cortar, rasgar e triturar alimentos.",
    "set_of_upper_jaw_teeth": "Trabalha com a arcada inferior para cortar, rasgar e triturar alimentos.",
    "sublingual_gland": "Produz saliva predominantemente mucosa, liberada no assoalho da boca.",
    "submandibular_gland": "Produz saliva mista, liberada pelo ducto submandibular no assoalho da boca.",
    "ventral_tongue": "Sua mucosa lisa reveste a face inferior móvel da língua em contato com o assoalho oral.",
}

ORDINALS = "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth".split()


def _disc_name(key: str) -> str:
    nucleus = key.startswith("nucleus_pulposus_of_")
    level = key.removeprefix("nucleus_pulposus_of_").removeprefix("intervertebral_disk_of_")
    if level == "axis":
        segment = "C2"
    else:
        number, region, _ = level.split("_")
        segment = {"cervical": "C", "thoracic": "T", "lumbar": "L"}[region] + str(ORDINALS.index(number) + 1)
    prefix = "Núcleo pulposo do disco" if nucleus else "Disco intervertebral"
    return f"{prefix} — {segment}"


def load_parts(cell_limit: int | None, terminology: dict):
    """Yield separate catalog entries and meshes in application coordinates."""
    with np.load(ASSET, allow_pickle=False) as data:
        for record in json.loads(str(data["catalog"])):
            node = record["node"]
            key = node.removeprefix("VH_F_")
            oral = record["group"] == "#VHFMouth"
            if oral:
                part = key.removesuffix("_L").removesuffix("_R")
                name = ORAL_NAMES[part]
                function = ORAL_FUNCTIONS[part]
                description = f"Estrutura da região oral do modelo feminino HRA: {name.casefold()}."
                if key.endswith("_L"):
                    name += " esquerda"
                elif key.endswith("_R"):
                    name += " direita"
            else:
                name = _disc_name(key)
                if key.startswith("nucleus_pulposus"):
                    description = "Porção central gelatinosa do disco intervertebral no nível indicado."
                    function = "Redistribui as forças compressivas no interior do disco."
                else:
                    description = "Estrutura entre corpos vertebrais adjacentes, composta por anel fibroso e núcleo pulposo."
                    function = "Distribui cargas e permite pequenos movimentos entre as vértebras."
            system = "Órgãos e vísceras" if oral else "Articulações, ligamentos e fáscias"
            source = "10.48539/HBM856.VZWZ.422" if oral else "10.48539/HBM824.BNBP.227"
            term = terminology.get(record["english"].casefold(), {})
            details = (
                ("Termo da fonte", record["english"]),
                ("Identificador ontológico", record["ontology"]),
                ("Objeto de referência", f"https://doi.org/{source}"),
                ("Fonte geométrica", "HuBMAP HRA united-female v1.10"),
                ("Licença desta malha", "CC BY 4.0"),
            )
            if key.endswith("sixth_lumbar_vertebra"):
                details += (("Numeração", "L6 é a designação desta referência feminina."),)
            structure = Structure(
                f"hra_f_v110_{key}", name, term.get("Latin") or "Não associado à TA2",
                system, description, function, details,
                "Cabeça" if oral else "Dorso e coluna", "feminino",
            )
            points, cells, normals = _simplify_geometry(
                data[node + "_p"], data[node + "_t"], None, cell_limit,
            )
            yield structure, _polydata(points, cells, normals, np.eye(4)), record["color"]
