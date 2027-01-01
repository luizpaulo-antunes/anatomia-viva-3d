"""Named, sex-specific references available in the viewer and its search index."""
from functools import lru_cache
import json
from pathlib import Path
from unicodedata import normalize, combining

from . import female_ct, female_hand, female_limb_nerves, female_supplements, female_vagus, hra_female, male_surface, zanatomy


REFERENCES = {
    "masculino": (("primary", "Anatomia interna · Z-Anatomy"), ("skin", "Superfície · HRA")),
    "feminino": (
        ("primary", "Corpo e órgãos · HRA"),
        ("skeleton", "Esqueleto e nervos dos membros"),
        ("muscles", "Musculatura da pelve e pernas"),
        ("hand", "Antebraço e mão direita · VU"),
        ("vagus", "Nervo vago e ramos · REVA"),
        ("ct", "Órgãos, vasos e ossos em posição · s1380"),
    ),
}
FEMALE_STUDY = (
    ("Ossos de corpo inteiro", "skeleton", "Sistema esquelético"),
    ("Nervos dos braços e pernas", "skeleton", "Sistema nervoso"),
    ("Encéfalo, medula e nervos ópticos", "primary", "Sistema nervoso"),
    ("Nervo vago e seus ramos", "vagus", "Sistema nervoso"),
    ("Músculos da pelve e pernas", "muscles", "Sistema muscular"),
    ("Mão e antebraço direitos", "hand", None),
    ("Órgãos e vísceras", "primary", "Órgãos e vísceras"),
    ("Artérias e veias", "primary", "Sistema cardiovascular"),
    ("Sistema linfático", "primary", "Sistema linfático"),
    ("Articulações e ligamentos", "primary", "Articulações, ligamentos e fáscias"),
)
EXTRA_LOADERS = {
    ("feminino", "skeleton"): female_supplements.load_skeleton,
    ("feminino", "muscles"): female_supplements.load_lower_limb_muscles,
    ("feminino", "vagus"): female_vagus.load_atlas,
    ("feminino", "ct"): female_ct.load_atlas,
    ("feminino", "hand"): female_hand.load_atlas,
    ("masculino", "skin"): male_surface.load_atlas,
}
INDEX_FILE = Path(__file__).with_name("data") / "reference_index.json"


def load_reference(profile, reference, data_dir, limit):
    if reference == "primary":
        if data_dir is None:
            raise FileNotFoundError("Instale a biblioteca em Dados → Instalar/atualizar atlas moderno.")
        loader = hra_female.load_atlas if profile == "feminino" else zanatomy.load_atlas
        atlas = loader(data_dir, max_cells_per_structure=limit)
    else:
        atlas = EXTRA_LOADERS[profile, reference](max_cells_per_structure=limit)
        if reference == "skeleton":
            atlas = female_limb_nerves.add_limb_nerves(atlas)
    if atlas.anatomical_profile != profile:
        raise ValueError("A referência carregada pertence a outro modelo.")
    return atlas


def search_key(text):
    return "".join(char for char in normalize("NFD", text.casefold()) if not combining(char))


@lru_cache(maxsize=1)
def reference_index():
    return json.loads(INDEX_FILE.read_text(encoding="utf-8"))
