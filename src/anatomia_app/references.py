"""Named, sex-specific references available in the viewer and its search index."""
from functools import lru_cache
import json
from pathlib import Path
from unicodedata import normalize, combining

from . import female_ct, female_ct_muscles, female_hand, female_limb_nerves, female_supplements, female_vagus, hra_female, male_surface, zanatomy


REFERENCES = {
    "masculino": (("primary", "Anatomia interna · Z-Anatomy"), ("skin", "Superfície · HRA")),
    "feminino": (
        ("primary", "Corpo e órgãos · HRA"),
        ("skeleton", "Esqueleto e nervos dos membros"),
        ("muscles", "Musculatura da pelve e pernas"),
        ("hand", "Antebraço e mão direita · VU"),
        ("vagus", "Nervo vago e ramos · REVA"),
        ("ct", "Músculos, órgãos, vasos e ossos · s1380"),
    ),
}
FEMALE_STUDY = (
    ("Ossos de corpo inteiro", "skeleton", "Sistema esquelético", None),
    ("Nervos dos braços e pernas", "skeleton", "Sistema nervoso", None),
    ("Plexo braquial e nervos do ombro", "skeleton", "Sistema nervoso", "Ombro e plexo braquial"),
    ("Encéfalo, medula e nervos ópticos", "primary", "Sistema nervoso", None),
    ("Nervo vago e seus ramos", "vagus", "Sistema nervoso", None),
    ("Músculos do ombro", "ct", "Sistema muscular", "Ombro"),
    ("Músculos do pescoço", "ct", "Sistema muscular", "Pescoço"),
    ("Músculos da pelve e pernas", "muscles", "Sistema muscular", None),
    ("Mão e antebraço direitos", "hand", None, None),
    ("Órgãos e vísceras", "primary", "Órgãos e vísceras", None),
    ("Artérias e veias", "primary", "Sistema cardiovascular", None),
    ("Sistema linfático", "primary", "Sistema linfático", None),
    ("Articulações e ligamentos", "primary", "Articulações, ligamentos e fáscias", None),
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
        if reference == "ct":
            atlas = female_ct_muscles.add_muscles(atlas, limit)
    if atlas.anatomical_profile != profile:
        raise ValueError("A referência carregada pertence a outro modelo.")
    return atlas


def search_key(text):
    return "".join(char for char in normalize("NFD", text.casefold()) if not combining(char))


@lru_cache(maxsize=1)
def reference_index():
    return json.loads(INDEX_FILE.read_text(encoding="utf-8"))
