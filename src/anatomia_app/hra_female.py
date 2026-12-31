from __future__ import annotations

import hashlib
import re
from collections.abc import Callable
from pathlib import Path

import numpy as np

from .atlas import AtlasModel
from .catalog import Structure
from .hra_female_supplement import STRUCTURE_COUNT as SUPPLEMENT_COUNT, load_parts
from .study_content import build_study_content, portuguese_name
from .zanatomy import (
    GLTF_TO_APP,
    LIGHTWEIGHT_CELL_LIMIT,
    _mesh_color,
    _polydata,
    _read_glb,
    _read_ta2,
    _simplify_geometry,
    _world_matrices,
)


HRA_FILENAME = "hra-female-united-v1.5.glb"
HRA_VERSION = "united-female v1.5"
HRA_SOURCE_STRUCTURE_COUNT = 888
HRA_EXCLUDED_GESTATIONAL_COUNT = 8
HRA_BASE_STRUCTURE_COUNT = HRA_SOURCE_STRUCTURE_COUNT - HRA_EXCLUDED_GESTATIONAL_COUNT
HRA_STRUCTURE_COUNT = HRA_BASE_STRUCTURE_COUNT + SUPPLEMENT_COUNT
HRA_SOURCE = "https://humanatlas.io/3d-reference-library"
HRA_LICENSE = "CC BY 4.0 — NIH/HuBMAP Human Reference Atlas"
LOD_SCHEMA = 2
ProgressCallback = Callable[[int, int, str], None]

GESTATIONAL_REFERENCE_ROOT = "VH_F_placenta"
BODY_SURFACE_NODE = "VH_F_skin"
BODY_SURFACE_COLOR = "#c9987a"

ROOT_SYSTEMS = {
    "VH_F_integumentary_system": ("Órgãos e vísceras", "Sistema tegumentar"),
    "VH_F_nervous_system": ("Sistema nervoso", "Sistema nervoso"),
    "VH_F_muscular_system": ("Sistema muscular", "Sistema muscular"),
    "VH_F_reproductive_system": ("Órgãos e vísceras", "Sistema reprodutor feminino"),
    "VH_F_digestive_system": ("Órgãos e vísceras", "Sistema digestório"),
    "VH_F_urinary_system": ("Órgãos e vísceras", "Sistema urinário"),
    "VH_F_circulatory_system": ("Sistema cardiovascular", "Sistema circulatório"),
    "VH_F_respiratory_system": ("Órgãos e vísceras", "Sistema respiratório"),
    "VH_F_lymphatic_system": ("Sistema linfático", "Sistema linfático"),
    "VH_F_skeletal_system": ("Sistema esquelético", "Sistema esquelético"),
}

# Exact terms that are either absent from the bundled TA2 table or whose HRA
# label is more specific. Remaining labels are translated compositionally by
# the reviewed anatomical vocabulary below.
EXACT_TRANSLATIONS = {
    "skin of body": "Pele do corpo",
    "areolar tubercle": "Tubérculo areolar",
    "mammary lobe": "Lobo mamário",
    "main lactiferous duct": "Ducto lactífero principal",
    "lactiferous sinus": "Seio lactífero",
    "interlobar adipose tissue of mammary gland": "Tecido adiposo interlobar da glândula mamária",
    "female areola": "Aréola feminina",
    "suspensory ligament of breast": "Ligamento suspensor da mama",
    "eye trabecular meshwork": "Malha trabecular do olho",
    "optic chiasma": "Quiasma óptico",
    "piriform cortex": "Córtex piriforme",
    "pineal body": "Glândula pineal",
    "fornix of brain": "Fórnice do cérebro",
    "cerebellar vermis": "Verme do cerebelo",
    "gyrus rectus": "Giro reto",
    "planum temporale": "Plano temporal",
    "planum polare": "Plano polar",
    "pontine nuclear group": "Grupo nuclear pontino",
    "pontine tegmentum": "Tegmento pontino",
    "chorionic plate": "Placa coriônica",
    "amnion": "Âmnio",
    "umbilical cord": "Cordão umbilical",
    "uterovesical pouch": "Escavação uterovesical",
    "lower uterine segment": "Segmento inferior do útero",
    "uterine cervix": "Colo do útero",
    "internal cervical os": "Óstio interno do colo do útero",
    "external cervical os": "Óstio externo do colo do útero",
    "ileocecal valve": "Válvula ileocecal",
    "common bile duct": "Ducto colédoco",
    "hepatic artery proper": "Artéria hepática própria",
    "celiac trunk": "Tronco celíaco",
    "arch of aorta": "Arco da aorta",
    "great vein of heart": "Veia cardíaca magna",
    "fused sacrum": "Sacro fusionado",
    "cervicovaginal junction": "Junção cervicovaginal",
    "fimbria of uterine tube": "Fímbria da tuba uterina",
    "posterior wall of uterus": "Parede posterior do útero",
    "anterior wall of uterus": "Parede anterior do útero",
    "uterine vein": "Veia uterina",
    "cornua": "Cornos uterinos",
}

PHRASES = {
    "interlobar adipose tissue": "tecido adiposo interlobar",
    "suspensory ligament": "ligamento suspensor",
    "palpebral conjunctiva": "conjuntiva palpebral",
    "upper eyelid": "pálpebra superior",
    "lower eyelid": "pálpebra inferior",
    "macula lutea": "mácula lútea",
    "scleral venous sinus": "seio venoso da esclera",
    "aqueous humor": "humor aquoso",
    "vitreous body": "corpo vítreo",
    "vitreous humor": "humor vítreo",
    "dura mater": "dura-máter",
    "optic nerve": "nervo óptico",
    "spinal cord": "medula espinal",
    "white matter": "substância branca",
    "gray matter": "substância cinzenta",
    "uterine tube": "tuba uterina",
    "round ligament": "ligamento redondo",
    "ovarian ligament": "ligamento próprio do ovário",
    "urinary bladder": "bexiga urinária",
    "papillary muscle": "músculo papilar",
    "pulmonary vein": "veia pulmonar",
    "pulmonary artery": "artéria pulmonar",
    "coronary artery": "artéria coronária",
    "bronchopulmonary segment": "segmento broncopulmonar",
    "segmental bronchus": "brônquio segmentar",
    "lobar bronchus": "brônquio lobar",
    "main bronchus": "brônquio principal",
    "lymphatic vessel": "vaso linfático",
    "lymph node": "linfonodo",
    "trabecular bone tissue": "tecido ósseo trabecular",
    "compact bone tissue": "tecido ósseo compacto",
    "articular cartilage": "cartilagem articular",
    "articular disk": "disco articular",
    "cruciate ligament": "ligamento cruzado",
    "anterior descending": "descendente anterior",
    "posterior descending": "descendente posterior",
    "lateral basal": "basal lateral",
    "medial basal": "basal medial",
    "anterior basal": "basal anterior",
    "posterior basal": "basal posterior",
}

WORDS = {
    "skin": "pele", "body": "corpo", "fat": "gordura", "adipose": "adiposo",
    "tissue": "tecido", "gland": "glândula", "areolar": "areolar", "tubercle": "tubérculo",
    "female": "feminina", "areola": "aréola", "mammary": "mamário", "breast": "mama",
    "lobe": "lobo", "main": "principal", "lactiferous": "lactífero", "duct": "ducto",
    "sinus": "seio", "retina": "retina", "fovea": "fóvea", "optic": "óptico",
    "disc": "disco", "conjunctiva": "conjuntiva", "sclera": "esclera", "choroid": "coroide",
    "pupil": "pupila", "ciliary": "ciliar", "processes": "processos", "lens": "cristalino",
    "junction": "junção", "aqueous": "aquoso", "humor": "humor", "eyeball": "bulbo ocular",
    "eye": "olho", "meshwork": "malha", "iris": "íris", "cornea": "córnea",
    "vitreous": "vítreo", "nerve": "nervo", "chiasma": "quiasma", "bulb": "bulbo",
    "brain": "cérebro", "cortex": "córtex", "nucleus": "núcleo", "nuclei": "núcleos",
    "nuclear": "nuclear", "gyrus": "giro", "gyri": "giros", "sulcus": "sulco",
    "thalamus": "tálamo", "forebrain": "prosencéfalo", "hindbrain": "rombencéfalo",
    "midbrain": "mesencéfalo", "cerebellum": "cerebelo", "cerebellar": "cerebelar",
    "vermis": "verme", "hippocampus": "hipocampo", "amygdaloid": "amigdaloide",
    "amygdalohippocampal": "amigdalo-hipocampal", "claustrum": "claustro",
    "putamen": "putâmen", "pallidus": "pálido", "globus": "globo", "accumbens": "accumbens",
    "pineal": "pineal", "habenular": "habenular", "pulvinar": "pulvinar", "fornix": "fórnice",
    "cerebral": "cerebral", "aqueduct": "aqueduto", "medulla": "medula", "oblongata": "oblonga",
    "pontine": "pontino", "tegmentum": "tegmento", "tract": "trato", "peduncle": "pedúnculo",
    "lobule": "lóbulo", "insula": "ínsula", "insular": "insular", "cuneus": "cúneo",
    "precuneus": "pré-cúneo", "cingulate": "do cíngulo", "paracingulate": "paracingular",
    "parahippocampal": "para-hipocampal", "occipital": "occipital", "temporal": "temporal",
    "frontal": "frontal", "orbital": "orbital", "fusiform": "fusiforme", "paracentral": "paracentral",
    "pretectal": "pré-tectal", "subthalamic": "subtalâmico", "mammillary": "mamilar",
    "septal": "septal", "central": "central", "complex": "complexo", "group": "grupo",
    "region": "região", "area": "área", "pole": "polo", "cortical": "cortical",
    "rostral": "rostral", "caudal": "caudal", "dorsal": "dorsal", "ventral": "ventral",
    "anterior": "anterior", "posterior": "posterior", "superior": "superior", "inferior": "inferior",
    "medial": "medial", "lateral": "lateral", "middle": "médio", "intermediate": "intermediário",
    "internal": "interno", "external": "externo", "deep": "profundo", "short": "curto",
    "long": "longo", "transverse": "transverso", "upper": "superior", "lower": "inferior",
    "head": "cabeça", "tail": "cauda", "horn": "corno", "canal": "canal",
    "cord": "cordão", "segment": "segmento", "segmental": "segmentar", "cervical": "cervical",
    "thoracic": "torácico", "lumbar": "lombar", "sacral": "sacral", "first": "primeiro",
    "second": "segundo", "third": "terceiro", "fourth": "quarto", "fifth": "quinto",
    "sixth": "sexto", "seventh": "sétimo", "eighth": "oitavo", "ninth": "nono",
    "tenth": "décimo", "eleventh": "décimo primeiro", "twelfth": "décimo segundo",
    "muscle": "músculo", "rectus": "reto", "oblique": "oblíquo", "femoris": "femoral",
    "tendon": "tendão", "quadriceps": "quadríceps", "plate": "placa", "placenta": "placenta",
    "vessels": "vasos", "amnion": "âmnio", "umbilical": "umbilical", "vagina": "vagina",
    "cervicovaginal": "cervicovaginal", "ampulla": "ampola", "isthmus": "istmo",
    "fimbria": "fímbria", "infundibulum": "infundíbulo", "uterine": "uterino",
    "uterus": "útero", "ovary": "ovário", "ovarian": "ovariano", "cornua": "cornos",
    "cervix": "colo", "wall": "parede", "pouch": "escavação", "os": "óstio",
    "digestive": "digestório", "colon": "cólon", "flexure": "flexura", "hepatic": "hepático",
    "splenic": "esplênico", "ileocecal": "ileocecal", "duodenal": "duodenal",
    "sphincter": "esfíncter", "hepatopancreatic": "hepatopancreático", "ileum": "íleo",
    "pancreatic": "pancreático", "bile": "biliar", "esophageal": "esofágico",
    "impression": "impressão", "liver": "fígado", "capsule": "cápsula", "quadrate": "quadrado",
    "caudate": "caudado", "triangular": "triangular", "kidney": "rim", "renal": "renal",
    "column": "coluna", "outer": "externo", "calyx": "cálice", "minor": "menor", "major": "maior",
    "fundus": "fundo", "urinary": "urinário", "bladder": "bexiga", "neck": "colo",
    "smooth": "liso", "trigone": "trígono", "ureteral": "ureteral", "orifice": "orifício",
    "heart": "coração", "cardiac": "cardíaco", "atrium": "átrio", "ventricle": "ventrículo",
    "papillary": "papilar", "valve": "válvula", "mitral": "mitral", "tricuspid": "tricúspide",
    "artery": "artéria", "vein": "veia", "venous": "venoso", "branch": "ramo", "branches": "ramos",
    "ophthalmic": "oftálmico", "portal": "porta", "carotid": "carótida", "brachiocephalic": "braquiocefálico",
    "rectal": "retal", "colic": "cólico", "ileocolic": "ileocólico", "sigmoid": "sigmoide",
    "pancreaticoduodenal": "pancreatoduodenal", "celiac": "celíaco", "trunk": "tronco",
    "cystic": "cístico", "proper": "próprio", "marginal": "marginal", "descending": "descendente",
    "circumflex": "circunflexo", "diagonal": "diagonal", "pulmonary": "pulmonar", "aorta": "aorta",
    "lung": "pulmão", "hilus": "hilo", "bronchopulmonary": "broncopulmonar",
    "bronchus": "brônquio", "lobar": "lobar", "trachea": "traqueia", "cartilage": "cartilagem",
    "lingular": "lingular", "apical": "apical", "gastric": "gástrico", "surface": "superfície",
    "spleen": "baço", "thymus": "timo", "lymph": "linfático", "lymphatic": "linfático",
    "vessel": "vaso", "node": "linfonodo", "afferent": "aferente", "efferent": "eferente",
    "follicle": "folículo", "cell": "célula", "domain": "domínio", "vasculature": "vasculatura",
    "bone": "osso", "fused": "fusionado", "sacrum": "sacro", "trabecular": "trabecular",
    "compact": "compacto", "ligament": "ligamento", "knee": "joelho", "joint": "articulação",
    "disk": "disco", "patellar": "patelar", "femur": "fêmur", "epiphysis": "epífise",
    "condyle": "côndilo", "intercondylar": "intercondilar", "fossa": "fossa",
    "vertebra": "vértebra", "vertebral": "vertebral", "mammalian": "humana", "enthesis": "êntese",
    "anterolateral": "anterolateral", "posteromedial": "posteromedial", "superomedial": "superomedial",
    "inferomedial": "inferomedial", "anterosuperior": "anterossuperior", "anteroinferior": "anteroinferior",
    "posterosuperior": "posterossuperior", "posteroinferior": "posteroinferior", "distal": "distal",
    "most": "mais", "point": "ponto", "part": "parte", "of": "de", "the": "", "and": "e",
    "plus": "com", "right": "", "left": "", "r": "", "l": "", "allen": "",
    "fl": "", "tl": "", "hth": "", "fugt": "", "t": "T",
    "accessory": "acessório", "agranular": "agranular", "ambiens": "ambiens",
    "angular": "angular", "basal": "basal", "basolateral": "basolateral",
    "basomedial": "basomedial", "bed": "leito", "brachium": "braço",
    "centromedian": "centromediano", "common": "comum", "conjunctivum": "conjuntivo",
    "coronary": "coronário", "cruciate": "cruzado", "epicondylar": "epicondilar",
    "frontomarginal": "frontomarginal", "geniculate": "geniculado",
    "hemisphere": "hemisfério", "heschls": "de Heschl", "incerta": "incerta",
    "limen": "limiar", "mammillothalamic": "mamilotalâmico",
    "mediodorsal": "mediodorsal", "medioventral": "medioventral",
    "midline": "linha média", "occipitotemporal": "occipitotemporal",
    "olfactory": "olfatório", "olive": "oliva", "parafascicular": "parafascicular",
    "paravermis": "paraverme", "perichondular": "pericondral",
    "perirhinal": "perirrinal", "piriform": "piriforme",
    "posteroventral": "posteroventral", "preoptic": "pré-óptico",
    "pyramidal": "piramidal", "reuniens": "reuniente", "stria": "estria",
    "supramarginal": "supramarginal", "supraoptic": "supraóptico",
    "supraparietal": "supraparietal", "terminalis": "terminal",
    "tuberal": "tuberal", "ventricular": "ventricular", "zona": "zona",
}

COMPONENT_TYPES = {
    5120: np.int8, 5121: np.uint8, 5122: np.int16,
    5123: np.uint16, 5125: np.uint32, 5126: np.float32,
}
COMPONENT_COUNTS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def _accessor(document: dict, binary: bytes, index: int) -> np.ndarray:
    item = document["accessors"][index]
    view = document["bufferViews"][item["bufferView"]]
    dtype = np.dtype(COMPONENT_TYPES[item["componentType"]]).newbyteorder("<")
    width = COMPONENT_COUNTS[item["type"]]
    offset = int(view.get("byteOffset", 0)) + int(item.get("byteOffset", 0))
    stride = int(view.get("byteStride", dtype.itemsize * width))
    values = np.ndarray(
        (int(item["count"]), width), dtype=dtype, buffer=binary,
        offset=offset, strides=(stride, dtype.itemsize),
    )
    return values.copy()


def _decode_mesh(document: dict, binary: bytes, mesh_index: int):
    point_parts: list[np.ndarray] = []
    face_parts: list[np.ndarray] = []
    normal_parts: list[np.ndarray] = []
    all_normals = True
    offset = 0
    for primitive in document["meshes"][mesh_index].get("primitives", []):
        if int(primitive.get("mode", 4)) != 4:
            raise ValueError("O HRA contém uma primitiva que não usa triângulos")
        points = _accessor(document, binary, primitive["attributes"]["POSITION"]).astype(np.float64)
        triangles = _accessor(document, binary, primitive["indices"]).reshape((-1, 3)).astype(np.int64)
        point_parts.append(points)
        face_parts.append(triangles + offset)
        normal_index = primitive.get("attributes", {}).get("NORMAL")
        if normal_index is None:
            all_normals = False
        else:
            normal_parts.append(_accessor(document, binary, normal_index).astype(np.float64))
        offset += len(points)
    if not point_parts:
        raise ValueError(f"Malha HRA vazia: {mesh_index}")
    normals = np.vstack(normal_parts) if all_normals and normal_parts else None
    return np.vstack(point_parts), np.vstack(face_parts), normals, _mesh_color(document, mesh_index)


def _clean_node_name(name: str) -> str:
    return name.removeprefix("VH_F_").replace("_", " ").strip()


def _source_label(node: dict) -> str:
    label = str(node.get("extras", {}).get("label", "")).strip()
    return _clean_node_name(node.get("name", "")) if not label or label == "-" else label


def _side(node: dict, label: str) -> str:
    raw = node.get("name", "")
    text = f" {label.casefold()} "
    if raw.endswith("_L") or "_L_" in raw or " left " in text:
        return "esquerdo"
    if raw.endswith("_R") or "_R_" in raw or " right " in text:
        return "direito"
    return ""


def _without_side(label: str) -> str:
    result = re.sub(r"\b(left|right)\b", "", label, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", result).strip(" _-")


def _translated_name(label: str, ta2: dict[str, dict[str, str]]) -> tuple[str, str, str]:
    base = _without_side(label)
    term = ta2.get(base.casefold(), {})
    if term.get("Portugues", "").strip():
        return (
            portuguese_name(base, term["Portugues"]),
            term.get("Latin", "").strip(),
            term.get("TA2ID", "").strip(),
        )
    exact = EXACT_TRANSLATIONS.get(base.casefold())
    if exact:
        return exact, "Termo latino não associado na fonte", ""
    translated = base.casefold()
    for source, target in sorted(PHRASES.items(), key=lambda pair: len(pair[0]), reverse=True):
        translated = re.sub(rf"\b{re.escape(source)}\b", target, translated)
    value = re.sub(
        r"\b[A-Za-z]+\b",
        lambda match: WORDS.get(match.group(0).casefold(), match.group(0)),
        translated,
    )
    value = re.sub(r"\s+", " ", value).strip()
    value = re.sub(r"\s+([,.;:)])", r"\1", value)
    value = re.sub(r"([(])\s+", r"\1", value)
    if not value:
        value = "Estrutura anatômica feminina"
    return value[0].upper() + value[1:], "Termo latino não associado na fonte", ""


def _parents(document: dict) -> dict[int, int]:
    result: dict[int, int] = {}
    for parent, node in enumerate(document.get("nodes", [])):
        for child in node.get("children", []):
            result[int(child)] = parent
    return result


def _root_system(document: dict, parents: dict[int, int], index: int) -> tuple[str, str]:
    current = index
    while parents.get(current) not in (None, 0):
        current = parents[current]
    name = document["nodes"][current].get("name", "")
    return ROOT_SYSTEMS.get(name, ("Órgãos e vísceras", "Sistema não classificado"))


def _has_ancestor_named(
    document: dict, parents: dict[int, int], index: int, name: str
) -> bool:
    current: int | None = index
    while current is not None:
        if document["nodes"][current].get("name") == name:
            return True
        current = parents.get(current)
    return False


def _identifier(node: dict, mesh_index: int) -> str:
    ontology = node.get("extras", {}).get("ontologyid", "")
    digest = hashlib.sha1(f"{node.get('name')}:{ontology}:{mesh_index}".encode()).hexdigest()[:16]
    return f"hra_f_{digest}"


def lod_cache_path(data_dir: Path, cell_limit: int) -> Path:
    return data_dir / f"lod-v{LOD_SCHEMA}-hra-female-v1.5-{cell_limit}.npz"


def _hra_cell_limit(mesh_name: str, limit: int | None) -> int | None:
    # One skin mesh covers the whole body. The ordinary per-organ limit
    # reduces its entire head to ~170 triangles and opens the closed surface.
    if mesh_name == BODY_SURFACE_NODE and limit is not None:
        return max(limit, 98_304)
    return limit


def build_lod_cache(
    data_dir: Path,
    cell_limit: int = LIGHTWEIGHT_CELL_LIMIT,
    progress: ProgressCallback | None = None,
) -> Path:
    document, binary = _read_glb(data_dir / HRA_FILENAME)
    arrays: dict[str, np.ndarray] = {}
    total = len(document.get("meshes", []))
    for mesh_index in range(total):
        points, triangles, normals, _color = _decode_mesh(document, binary, mesh_index)
        limit = _hra_cell_limit(document["meshes"][mesh_index]["name"], cell_limit)
        points, triangles, _normals = _simplify_geometry(points, triangles, normals, limit)
        arrays[f"p{mesh_index}"] = np.asarray(points, dtype=np.float32)
        arrays[f"t{mesh_index}"] = np.asarray(triangles, dtype=np.int32)
        if progress:
            progress(mesh_index + 1, total, HRA_FILENAME)
    destination = lod_cache_path(data_dir, cell_limit)
    partial = destination.with_suffix(destination.suffix + ".part")
    with partial.open("wb") as output:
        np.savez_compressed(output, **arrays)
    partial.replace(destination)
    return destination


def load_atlas(data_dir: Path, max_cells_per_structure: int | None = None) -> AtlasModel:
    document, binary = _read_glb(data_dir / HRA_FILENAME)
    ta2 = _read_ta2(data_dir / "TA2.csv")
    transforms = _world_matrices(document)
    parents = _parents(document)
    meshes = {}
    colors = {}
    structures: list[Structure] = []
    cache = None
    if max_cells_per_structure is not None:
        try:
            cache = np.load(lod_cache_path(data_dir, max_cells_per_structure), allow_pickle=False)
        except (OSError, ValueError):
            cache = None
    try:
        for node_index, node in enumerate(document.get("nodes", [])):
            if "mesh" not in node:
                continue
            # HRA supplies placenta, amnion and umbilical structures as a
            # separate gestational reference object in front of the body.
            # They are not spatially registered inside this non-pregnant body.
            if _has_ancestor_named(
                document, parents, node_index, GESTATIONAL_REFERENCE_ROOT
            ):
                continue
            mesh_index = int(node["mesh"])
            if cache is not None and f"p{mesh_index}" in cache and f"t{mesh_index}" in cache:
                points = np.asarray(cache[f"p{mesh_index}"])
                triangles = np.asarray(cache[f"t{mesh_index}"])
                normals = None
                color = _mesh_color(document, mesh_index)
            else:
                points, triangles, normals, color = _decode_mesh(document, binary, mesh_index)
                points, triangles, normals = _simplify_geometry(
                    points, triangles, normals,
                    _hra_cell_limit(document["meshes"][mesh_index]["name"], max_cells_per_structure),
                )
            identifier = _identifier(node, mesh_index)
            meshes[identifier] = _polydata(
                points, triangles, normals, GLTF_TO_APP @ transforms[node_index]
            )
            is_body_surface = node.get("name") == BODY_SURFACE_NODE
            if is_body_surface and normals is None:
                # Decimation drops point normals. Reconstruct them without
                # splitting vertices, so the skin stays a single closed surface.
                meshes[identifier].compute_normals(
                    cell_normals=False, split_vertices=False, inplace=True,
                )
            colors[identifier] = BODY_SURFACE_COLOR if is_body_surface else color
            label = _source_label(node)
            side = _side(node, label)
            portuguese, latin, ta2_id = _translated_name(label, ta2)
            suffix = f" — lado {side}" if side else ""
            system, subsystem = _root_system(document, parents, node_index)
            study = build_study_content(portuguese, label, system, "")
            region = (
                "Corpo inteiro"
                if is_body_surface
                else "Pelve e períneo"
                if subsystem == "Sistema reprodutor feminino"
                else study.region
            )
            extras = node.get("extras", {})
            source_note = (
                "Allen Human Brain Atlas; referência espelhada e ajustada pelo HRA ao corpo feminino"
                if node["name"].startswith("Allen_") else f"NIH/HuBMAP HRA {HRA_VERSION}"
            )
            structures.append(
                Structure(
                    identifier,
                    f"{portuguese}{suffix}",
                    f"{latin}{suffix}",
                    system,
                    study.description,
                    study.function,
                    (
                        ("Sistema HRA", subsystem),
                        ("Região anatômica", region),
                        ("Lateralidade", side.capitalize() if side else "Não se aplica ou não informada"),
                        ("Identificador ontológico", extras.get("ontologyid", "Não informado")),
                        ("Identificador TA2", ta2_id or "Não associado automaticamente"),
                        ("Modelo anatômico", "Feminino — Visible Human Female"),
                        ("Fonte geométrica", source_note),
                        ("Licença desta malha", HRA_LICENSE),
                    ),
                    region,
                    "feminino",
                    is_body_surface,
                )
            )
    finally:
        if cache is not None:
            cache.close()
    if len(structures) != HRA_BASE_STRUCTURE_COUNT:
        raise ValueError(
            f"A revisão HRA v1.5 esperava {HRA_BASE_STRUCTURE_COUNT} estruturas, mas carregou {len(structures)}"
        )
    for item, mesh, color in load_parts(max_cells_per_structure, ta2):
        structures.append(item)
        meshes[item.id] = mesh
        colors[item.id] = color
    if len(structures) != HRA_STRUCTURE_COUNT:
        raise ValueError("O complemento feminino HRA v1.10 está incompleto.")
    return AtlasModel(
        meshes=meshes,
        structures=tuple(structures),
        label="Feminino — Human Reference Atlas",
        version=f"{HRA_VERSION} + boca e discos v1.10",
        source=HRA_SOURCE,
        license_name=HRA_LICENSE,
        attribution="NIH/HuBMAP Human Reference Atlas",
        revision="united-female v1.5 e v1.10",
        coverage_note=(
            f"{HRA_STRUCTURE_COUNT} estruturas no espaço nativo do HRA feminino. "
            f"A boca e a coluna incluem {SUPPLEMENT_COUNT} estruturas de united-female v1.10. "
            "O atlas inclui a superfície corporal e as estruturas internas segmentadas "
            "pela fonte. A cobertura de ossos e músculos é parcial. "
            f"As {HRA_EXCLUDED_GESTATIONAL_COUNT} malhas da referência gestacional "
            "são um conjunto separado e ficam fora da cena."
        ),
        colors=colors,
    )
