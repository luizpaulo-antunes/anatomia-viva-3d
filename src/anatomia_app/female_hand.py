"""Measured right forearm and hand attachment sites and axes from a female dissection."""

import json
from pathlib import Path

import numpy as np
import pyvista as pv

from .atlas import AtlasModel
from .catalog import Structure


SOURCE = "https://doi.org/10.6084/m9.figshare.4434791.v1"
ASSET = Path(__file__).with_name("data") / "female_hand_vu.json"
VERSION = "Mirakhorlo et al. · suplemento 2 v1"
LICENSE = "Creative Commons Atribuição 4.0 Internacional (CC BY 4.0)"
ARM = "Antebraço, punho e mão direitos"
ARTICULAR = "Articulações, ligamentos e fáscias"
DIGITS = ("polegar", "indicador", "dedo médio", "anelar", "dedo mínimo")
NAMES = {
    "ECRL": "Extensor radial longo do carpo", "ECRB": "Extensor radial curto do carpo",
    "ECU": "Extensor ulnar do carpo", "PL": "Palmar longo", "FCU": "Flexor ulnar do carpo",
    "FCR": "Flexor radial do carpo", "Sup": "Supinador", "PrQ": "Pronador quadrado",
    "PrT": "Pronador redondo", "EPL": "Extensor longo do polegar", "EPB": "Extensor curto do polegar",
    "AbPL": "Abdutor longo do polegar", "AbPB": "Abdutor curto do polegar",
    "FPBs": "Flexor curto do polegar, cabeça superficial", "OPP": "Oponente do polegar",
    "FPL": "Flexor longo do polegar", "AdPt": "Adutor do polegar, cabeça transversa",
    "AdPo": "Adutor do polegar, cabeça oblíqua", "FPBd": "Flexor curto do polegar, cabeça profunda",
    "EDC": "Extensor dos dedos, origem comum", "EDC2": "Extensor dos dedos, porção do indicador",
    "EI": "Extensor do indicador", "FDS": "Flexor superficial dos dedos, origem comum",
    "FDP": "Flexor profundo dos dedos, origem comum", "LU1": "Primeiro lumbrical",
    "LU2": "Segundo lumbrical", "EDM": "Extensor do dedo mínimo",
    "EDM4": "Extensor dos dedos, origem do ramo para o anelar (EDM4)",
    "FDM": "Flexor do dedo mínimo", "ADM": "Abdutor do dedo mínimo", "ODM": "Oponente do dedo mínimo",
}
for index, digit in enumerate(DIGITS[1:], 2):
    NAMES[f"FDS{index}"] = f"Flexor superficial dos dedos, porção do {digit}"
    NAMES[f"FDP{index}"] = f"Flexor profundo dos dedos, porção do {digit}"
for index in range(1, 5):
    NAMES[f"DI{index}"] = f"Interósseo dorsal {index}"
for index, digit in ((2, "indicador"), (3, "anelar"), (4, "dedo mínimo")):
    NAMES[f"PI{index}"] = f"Interósseo palmar do {digit}"


def _viewer_axes(xyz):
    # The radial styloid is at +X, elbow at +Y and dorsal hand at +Z in the source.
    # The right hand's radial, proximal and dorsal directions are -L, +S and +P.
    x, y, z = xyz
    return np.array((-x, z, y), dtype=float)


def _combine(parts):
    return parts[0].append_polydata(*parts[1:]).triangulate() if len(parts) > 1 else parts[0].triangulate()


def _line(start, end, radius, sides):
    return pv.Line(start, end).tube(radius=radius, n_sides=sides)


def _site_mesh(code, sites, wrap, sides):
    origins, insertions, via, parts = [], [], [], []
    for site in sites:
        if code == "FPBd" and site["xyz"] == [9.1, 124.3, 118.6]:
            # Published as MC3 but situated outside the hand. Retain raw row in the asset.
            continue
        point = _viewer_axes(site["xyz"]) / 1000
        parts.append(pv.Sphere(radius=0.0015, center=point, theta_resolution=sides, phi_resolution=sides))
        if wrap:
            continue  # the wrap numbers denote landmarks, not a serial path
        role = site["role"].upper()
        if role.startswith("O"):
            origins.append(point)
        elif role.startswith("I"):
            insertions.append(point)
        elif role == "VIA":
            via.append(point)
    # Via points are listed distal-to-proximal. Never connect two origins end-to-end.
    links = list(zip(via, via[1:]))
    if via:
        links.extend((p, via[0]) for p in insertions)
        links.extend((via[-1], p) for p in origins)
    elif len(origins) == 1 or len(insertions) == 1:
        links.extend((a, b) for a in insertions for b in origins)
    for a, b in links:
        if np.linalg.norm(b - a) > 1e-9:
            parts.append(_line(a, b, 0.00064, sides))
    return _combine(parts)


def _joint_name(code):
    if code in ("Elbow", "Wrist"):
        return "Cotovelo" if code == "Elbow" else "Punho"
    joint, digit = code.split()
    names = {"CMC": "Carpometacarpal", "MCP": "Metacarpofalângica", "IP": "Interfalângica",
             "PIP": "Interfalângica proximal", "DIP": "Interfalângica distal"}
    return f"{names[joint]} do {DIGITS[int(digit) - 1]}"


def load_atlas(max_cells_per_structure: int | None = None) -> AtlasModel:
    data = json.loads(ASSET.read_text(encoding="utf-8"))
    meshes, colors, structures = {}, {}, []
    sides = 8 if max_cells_per_structure else 12
    for code, group in data["groups"].items():
        wrap = code.lower().startswith("extwrap")
        if wrap:
            name = f"Expansão extensora do {DIGITS[int(code[-1]) - 1]}"
        else:
            name = NAMES[code]
        identifier = f"vu_f_hand_{code.lower()}"
        meshes[identifier] = _site_mesh(code, group["sites"], wrap, sides)
        colors[identifier] = "#e6cc9c" if wrap else "#c66555"
        details = [("Registro de origem", f"Tabela 7 · {code} · {group['source_name']}"),
                   ("Representação", "Esferas em coordenadas medidas na dissecção. "
                    "As linhas unem pontos por interpolação reta e sua espessura é ilustrativa."),
                   ("Fonte", SOURCE)]
        if code == "FPBd":
            details.append(("Observação", "Um ponto de origem atribuído ao MC3 foi omitido da vista: "
                            "suas coordenadas publicadas ficam fora da mão."))
        structures.append(Structure(identifier, name, "", ARTICULAR if wrap else "Sistema muscular",
                                    f"Pontos da dissecção feminina do membro superior direito referentes a {name.lower()}.",
                                    "Localiza os marcos digitais da expansão extensora." if wrap else
                                    "Localiza os pontos de origem, inserção ou passagem registrados para esta porção.",
                                    tuple(details), ARM, "feminino"))
    movements = {"Flexion": "flexão", "Pronation": "pronação", "Abduction": "abdução",
                 "MCP5f": "flexão", "MCP5a": "abdução", "PIP5": "flexão", "DIP5": "flexão"}
    for code, axes in data["joints"].items():
        identifier = f"vu_f_hand_joint_{code.replace(' ', '_').lower()}"
        parts = []
        for axis in axes:
            pivot = _viewer_axes(axis["pivot"]) / 1000
            vector = _viewer_axes(axis["direction"])
            half = 0.009 * vector / np.linalg.norm(vector)
            parts.extend([pv.Sphere(radius=0.002, center=pivot, theta_resolution=sides, phi_resolution=sides),
                          _line(pivot - half, pivot + half, 0.00085, sides)])
        meshes[identifier] = _combine(parts)
        colors[identifier] = "#6fb3c7"
        name = _joint_name(code)
        structures.append(Structure(identifier, f"{name} — eixos de rotação", "", ARTICULAR,
                                    f"Pivôs e orientações dos eixos registrados para {name.lower()}.",
                                    "Mostra o eixo do movimento no referencial da dissecção.",
                                    (("Movimentos", ", ".join(movements[a["name"]] for a in axes)),
                                     ("Registro de origem", f"Tabela 3 · {code}"),
                                     ("Representação", "Comprimento e espessura dos eixos são ilustrativos."),
                                     ("Fonte", SOURCE)), ARM, "feminino"))
    return AtlasModel(meshes=meshes, structures=tuple(structures), label="Feminino · mão, punho e antebraço direitos",
                      source=SOURCE, version=VERSION, revision=VERSION, license_name=LICENSE,
                      attribution="Mojtaba Mirakhorlo e colaboradores · Vrije Universiteit Amsterdam e TU Delft",
                      colors=colors, coverage_note="Dissecção de um membro superior direito feminino. "
                      "46 grupos de pontos musculares, 5 expansões extensoras e 24 eixos em 17 articulações. "
                      "As esferas marcam medições e as linhas representam ligações esquemáticas.")
