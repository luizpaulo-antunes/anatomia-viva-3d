"""Build the two independent female references from their credited source exports.

Pass BoneHub's webpage/Mesh/02_Female and Human-Atlas's public/models.
Source revisions and licenses are recorded in THIRD_PARTY_LICENSES.md.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pyvista as pv


_BONE_NAMES = {
    "SKULL_CRANIAL_MAXILLA": "Crânio e maxila",
    "SKULL_MANDIBLE": "Mandíbula",
    "SACRUM": "Sacro e cóccix",
    "STERNUM": "Esterno",
    "CLAVICLE": "Clavícula",
    "SCAPULA": "Escápula",
    "HUMERUS": "Úmero",
    "RADIUS": "Rádio",
    "ULNA": "Ulna",
    "HIP": "Osso do quadril",
    "FEMUR": "Fêmur",
    "PATELLA": "Patela",
    "TIBIA": "Tíbia",
    "FIBULA": "Fíbula",
    "SCAPHOID": "Escafoide",
    "LUNATE": "Semilunar",
    "TRIQUETRUM": "Piramidal",
    "PISIFORM": "Pisiforme",
    "TRAPEZIUM": "Trapézio",
    "TRAPEZOID": "Trapezoide",
    "CAPITATE": "Capitato",
    "HAMATE": "Hamato",
    "TALUS": "Tálus",
    "CALCANEUS": "Calcâneo",
    "NAVICULAR": "Navicular",
    "CUBOID": "Cuboide",
    "MEDIAL_CUNEIFORM": "Cuneiforme medial",
    "INTERMEDIATE_CUNEIFORM": "Cuneiforme intermédio",
    "LATERAL_CUNEIFORM": "Cuneiforme lateral",
}

_BONE_REGIONS = {
    "SKULL": "Cabeça",
    "SPINAL_COLUMN": "Dorso e coluna",
    "THORAX": "Tórax",
    "UPPER_EXTREMITY_LEFT": "Membro superior",
    "UPPER_EXTREMITY_RIGHT": "Membro superior",
    "HAND_LEFT": "Membro superior",
    "HAND_RIGHT": "Membro superior",
    "LOWER_EXTREMITY_LEFT": "Membro inferior",
    "LOWER_EXTREMITY_RIGHT": "Membro inferior",
    "FOOT_LEFT": "Membro inferior",
    "FOOT_RIGHT": "Membro inferior",
}

_MUSCLE_NAMES = {
    "Adductor brevis": "Músculo adutor curto",
    "Adductor longus": "Músculo adutor longo",
    "Adductor magnus": "Músculo adutor magno",
    "Biceps femoris long": "Cabeça longa do músculo bíceps femoral",
    "Biceps femoris short": "Cabeça curta do músculo bíceps femoral",
    "Extensor digitorum longus": "Músculo extensor longo dos dedos",
    "Extensor hallucis longus": "Músculo extensor longo do hálux",
    "Flexor digitorum longus": "Músculo flexor longo dos dedos",
    "Flexor hallucis longus": "Músculo flexor longo do hálux",
    "Gastrocnemius lateral": "Cabeça lateral do músculo gastrocnêmio",
    "Gastrocnemius medial": "Cabeça medial do músculo gastrocnêmio",
    "Gluteus maximus": "Músculo glúteo máximo",
    "Gluteus medius": "Músculo glúteo médio",
    "Gluteus minimus": "Músculo glúteo mínimo",
    "Gracilis": "Músculo grácil",
    "Iliacus": "Músculo ilíaco",
    "Inferior gemellus": "Músculo gêmeo inferior",
    "Obturator externus": "Músculo obturador externo",
    "Obturator internus": "Músculo obturador interno",
    "Pectineus": "Músculo pectíneo",
    "Peroneus longus": "Músculo fibular longo",
    "Piriformis": "Músculo piriforme",
    "Plantaris": "Músculo plantar",
    "Popliteus": "Músculo poplíteo",
    "Psoas major": "Músculo psoas maior",
    "Quadratus femoris": "Músculo quadrado femoral",
    "Rectus femoris": "Músculo reto femoral",
    "Sartorius": "Músculo sartório",
    "Semimembranosus": "Músculo semimembranáceo",
    "Semitendinosus": "Músculo semitendíneo",
    "Soleus": "Músculo sóleo",
    "Superior gemellus": "Músculo gêmeo superior",
    "Tensor fasciae latae": "Músculo tensor da fáscia lata",
    "Tibialis anterior": "Músculo tibial anterior",
    "Tibialis posterior": "Músculo tibial posterior",
    "Vastus intermedius": "Músculo vasto intermédio",
    "Vastus lateralis": "Músculo vasto lateral",
    "Vastus medialis": "Músculo vasto medial",
}


def _side_from_stem(stem: str) -> tuple[str, str]:
    if stem.endswith("_LEFT"):
        return stem.removesuffix("_LEFT"), "esquerdo"
    if stem.endswith("_RIGHT"):
        return stem.removesuffix("_RIGHT"), "direito"
    return stem, ""


def _bone_name(stem: str) -> tuple[str, str, str]:
    base, side = _side_from_stem(stem)
    match = re.fullmatch(r"VERTEBRA_([CLT])(\d+)", base)
    if match:
        kind = {"C": "cervical", "T": "torácica", "L": "lombar"}[match.group(1)]
        name = f"Vértebra {kind} {match.group(1)}{match.group(2)}"
    elif match := re.fullmatch(r"RIB_(\d+)", base):
        name = f"{match.group(1)}ª costela"
    elif match := re.fullmatch(r"METACARPAL_(\d+)", base):
        name = f"{match.group(1)}º metacarpal"
    elif match := re.fullmatch(r"METATARSAL_(\d+)", base):
        name = f"{match.group(1)}º metatarsal"
    elif match := re.fullmatch(r"PHALANGE_HAND_(\d+)", base):
        name = f"Falanges do {match.group(1)}º dedo da mão"
    elif match := re.fullmatch(r"PHALANGE_FOOT_(\d+)", base):
        name = f"Falanges do {match.group(1)}º dedo do pé"
    else:
        name = _BONE_NAMES.get(base, base.replace("_", " ").title())
    return name, side, base.replace("_", " ").title()


def skeleton_parts(directory: Path):
    for path in sorted(directory.rglob("*.stl")):
        mesh = pv.read(path)
        name, side, english = _bone_name(path.stem)
        region = _BONE_REGIONS[path.parent.name]
        if path.stem.startswith("HIP_") or path.stem == "SACRUM":
            region = "Pelve e períneo"
        metadata = (f"female_bonehub_{path.stem.lower()}", name, side, english, region)
        yield metadata, mesh.points * 0.001, mesh.faces.reshape(-1, 4)[:, 1:]


def muscle_parts(directory: Path):
    source = json.loads((directory / "atlas-female.json").read_text(encoding="utf-8"))
    if source["sex"] != "female":
        raise ValueError("O catálogo de origem deve ser o feminino")
    chunks = {}
    for part in source["parts"]:
        if part["system"] != "donor-muscle":
            continue
        chunk = part["chunk"]
        if chunk not in chunks:
            chunks[chunk] = (directory / f"female-{chunk}.bin").read_bytes()
        binary = chunks[chunk]
        points = np.frombuffer(binary, dtype="<f4", count=part["vertexCount"] * 3,
                               offset=part["positions"]).reshape(-1, 3)
        triangles = np.frombuffer(binary, dtype="<u4", count=part["indexCount"],
                                  offset=part["indices"]).reshape(-1, 3)
        english, laterality = part["name"].removesuffix(")").rsplit(" (", 1)
        side = {"left": "esquerdo", "right": "direito"}[laterality]
        metadata = (f"female_denver_{part['id'].lower()}", _MUSCLE_NAMES[english.removesuffix(" head")],
                    side, english, "Membro inferior")
        # Source y-up, z-anterior; VTK scene z-up, negative y anterior.
        yield metadata, np.column_stack((points[:, 0], -points[:, 2], points[:, 1])), triangles


def write_pack(path: Path, parts, expected: int) -> None:
    catalog = []
    arrays = {}
    for entry, points, triangles in parts:
        identifier = entry[0]
        if identifier in arrays or not np.isfinite(points).all():
            raise ValueError(f"Malha duplicada ou coordenadas inválidas: {identifier}")
        if triangles.min() < 0 or triangles.max() >= len(points):
            raise ValueError(f"Índice de triângulo inválido: {identifier}")
        a, b, c = points[triangles].transpose(1, 0, 2)
        surface = np.cross(b - a, c - a)
        triangles = triangles[np.any(surface != 0, axis=1)]
        if not len(triangles):
            raise ValueError(f"Malha vazia: {identifier}")
        # Compact unused vertices after dropping zero-area triangles.
        used, indices = np.unique(triangles.ravel(), return_inverse=True)
        arrays[identifier] = points[used].astype("<f4")
        arrays[f"{identifier}_triangles"] = indices.reshape(-1, 3).astype("<i4")
        catalog.append(entry)
    if len(catalog) != expected:
        raise ValueError(f"Esperadas {expected} estruturas, encontradas {len(catalog)}")
    arrays["catalog"] = np.array(json.dumps(catalog, ensure_ascii=False))
    np.savez_compressed(path, **arrays)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bonehub_female", type=Path)
    parser.add_argument("human_atlas_models", type=Path)
    parser.add_argument("--output", type=Path, default=Path("src/anatomia_app/data"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    write_pack(args.output / "female_bonehub.npz", skeleton_parts(args.bonehub_female), 143)
    write_pack(args.output / "female_denver.npz", muscle_parts(args.human_atlas_models), 76)
