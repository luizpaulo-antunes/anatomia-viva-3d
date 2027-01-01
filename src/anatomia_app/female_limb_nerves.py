"""Teaching paths drawn against the female BoneHub skeleton in its native frame."""

from dataclasses import replace
from math import dist

import numpy as np
import pyvista as pv

from .catalog import Structure
from .female_nerve_branches import BRANCHES, SHOULDER, plexus_paths

SYSTEM = "Sistema nervoso"
SOURCE = "https://openstax.org/books/anatomy-and-physiology-2e/pages/13-4-the-peripheral-nervous-system"
SOURCE_DETAIL = "https://www.ncbi.nlm.nih.gov/books/NBK554335/"
# Points are left / posterior / superior in millimetres of the BoneHub mesh.
# Both sides are authored separately to follow the donor's stance and wrists.
# The three lower-limb branches meet at the chosen level of sciatic division.
_LEFT_KNEE = (326, 291, 540)
_RIGHT_KNEE = (146, 308, 537)
PATHS = (
    ("mediano", "Nervo mediano", "Nervus medianus", "Membro superior", "C5–T1",
     "Segue na face medial do braço, passa anteriormente ao cotovelo e entra na mão pelo túnel do carpo.",
     "Inerva a maioria dos flexores do antebraço e parte dos músculos do polegar. Conduz sensibilidade da porção lateral da palma e dos dedos correspondentes.",
     ((382, 258, 1436), (412, 235, 1378), (419, 234, 1308), (434, 234, 1225),
      (451, 231, 1180), (453, 202, 1129), (438, 171, 1074), (422, 150, 1046), (409, 143, 1021)),
     ((109, 260, 1427), (80, 237, 1368), (69, 228, 1295), (63, 229, 1223),
      (40, 226, 1174), (30, 213, 1121), (43, 171, 1061), (52, 155, 1018), (62, 156, 991))),
    ("ulnar", "Nervo ulnar", "Nervus ulnaris", "Membro superior", "C8–T1",
     "Passa atrás do epicôndilo medial do úmero e segue do lado ulnar do antebraço até o canal de Guyon.",
     "Inerva parte dos flexores do antebraço e a maior parte dos músculos intrínsecos da mão. Conduz sensibilidade do dedo mínimo e de parte do anelar.",
     ((379, 264, 1432), (405, 248, 1367), (415, 254, 1293), (424, 281, 1242),
      (425, 282, 1205), (446, 247, 1160), (435, 211, 1099), (424, 195, 1071), (418, 188, 1049), (408, 180, 1033), (407, 169, 1019)),
     ((111, 266, 1423), (86, 252, 1360), (75, 259, 1290), (71, 280, 1237),
      (71, 285, 1195), (43, 265, 1155), (52, 229, 1090), (57, 208, 1051), (59, 200, 1023), (58, 196, 1009), (56, 180, 990))),
    ("radial", "Nervo radial (trajeto principal)", "Nervus radialis", "Membro superior", "C5–T1",
     "Passa atrás da diáfise do úmero, contorna o braço lateralmente e chega à face anterior do cotovelo. O trecho distal acompanha o ramo superficial.",
     "Inerva os extensores do braço e do antebraço. O ramo superficial conduz sensibilidade de parte do dorso da mão.",
     ((380, 276, 1432), (405, 298, 1382), (443, 314, 1321), (463, 307, 1292), (473, 269, 1259),
      (476, 252, 1211), (479, 236, 1164), (462, 197, 1100), (425, 128, 1058), (406, 122, 1014)),
     ((108, 268, 1420), (83, 299, 1373), (49, 313, 1318), (26, 312, 1292), (7, 287, 1259),
      (1, 247, 1217), (10, 231, 1168), (14, 204, 1110), (48, 151, 1034), (66, 132, 987))),
    ("femoral", "Nervo femoral", "Nervus femoralis", "Membro inferior", "L2–L4",
     "Origina-se no plexo lombar, desce entre o psoas maior e o ilíaco, passa sob o ligamento inguinal e termina em ramos na coxa.",
     "Inerva principalmente o quadríceps e participa da sensibilidade da coxa anterior. Seu ramo safeno leva sensibilidade da porção medial da perna.",
     ((279, 254, 1112), (288, 237, 1062), (299, 223, 1004), (310, 208, 951),
      (315, 187, 897), (323, 178, 857), (324, 175, 822)),
     ((202, 255, 1114), (192, 239, 1065), (180, 225, 1006), (171, 209, 953),
      (162, 191, 895), (151, 183, 852), (148, 180, 816))),
    ("ciatico", "Nervo ciático", "Nervus ischiadicus", "Membro inferior", "L4–S3",
     "Sai da pelve pelo forame isquiático maior, geralmente abaixo do piriforme, e desce pela coxa posterior até dividir-se em tibial e fibular comum.",
     "Inerva músculos posteriores da coxa e, por meio de seus ramos, grande parte da perna e do pé.",
     ((275, 269, 968), (293, 280, 928), (316, 304, 885), (330, 313, 840),
      (343, 301, 763), (337, 297, 651), _LEFT_KNEE),
     ((203, 272, 968), (185, 284, 928), (163, 307, 885), (150, 315, 840),
      (131, 312, 760), (137, 309, 649), _RIGHT_KNEE)),
    ("tibial", "Nervo tibial", "Nervus tibialis", "Membro inferior", "L4–S3",
     "Atravessa a fossa poplítea, desce na região posterior da perna e passa atrás do maléolo medial antes de atingir a planta do pé.",
     "Inerva a musculatura posterior da perna e, por seus ramos plantares, participa do controle e da sensibilidade da planta do pé.",
     (_LEFT_KNEE, (319, 311, 497), (315, 323, 444), (307, 315, 354),
      (289, 303, 254), (253, 299, 169), (242, 288, 137), (247, 258, 113)),
     (_RIGHT_KNEE, (151, 327, 488), (156, 339, 430), (165, 329, 340),
      (185, 321, 236), (228, 308, 157), (241, 292, 125), (239, 269, 106))),
    ("fibular", "Nervo fibular comum", "Nervus fibularis communis", "Membro inferior", "L4–S2",
     "Dirige-se lateralmente na fossa poplítea e contorna o colo da fíbula, onde se divide em ramos superficial e profundo.",
     "Por seus ramos, inerva músculos dos compartimentos anterior e lateral da perna e conduz sensibilidade de parte do dorso do pé.",
     (_LEFT_KNEE, (343, 306, 505), (357, 292, 469), (362, 277, 455), (354, 259, 451)),
     (_RIGHT_KNEE, (131, 321, 500), (118, 310, 462), (118, 293, 446), (128, 277, 442))),
)


def add_limb_nerves(atlas):
    """Add selectable schematic nerve paths to the female skeleton."""
    structures = list(atlas.structures)
    meshes = dict(atlas.meshes)
    colors = dict(atlas.colors)
    paths = (*PATHS, *BRANCHES, *plexus_paths())
    main_nerves = {path[0] for path in PATHS}
    for code, name, latin, region, roots, course, function, left, right in paths:
        for side, points in (("esquerdo", left), ("direito", right)):
            identifier = f"female_nerve_{code}_{side}"
            length_mm = sum(dist(a, b) for a, b in zip(points, points[1:]))
            curve = pv.Spline(np.asarray(points) / 1000, n_points=max(24, int(length_mm / 5)))
            radius = .0018 if code in main_nerves else .0013
            meshes[identifier] = curve.tube(radius=radius, n_sides=10)
            colors[identifier] = "#f6bf47"
            structures.append(Structure(
                id=identifier, name=f"{name} — lado {side}", latin_name=latin, system=SYSTEM,
                region=region, description=course, function=function, anatomical_profile="feminino",
                details=(("Raízes usuais", roots),
                         ("Representação", "Trajeto didático desenhado no esqueleto feminino. "
                          "Posição e espessura aproximadas, com foco nas relações anatômicas."),
                         ("Referências anatômicas",
                          "https://www.ncbi.nlm.nih.gov/books/NBK526056/" if region == SHOULDER
                          else f"{SOURCE} · {SOURCE_DETAIL}")),
            ))
    return replace(
        atlas, structures=tuple(structures), meshes=meshes, colors=colors,
        label="Esqueleto e nervos dos membros — Feminino",
        coverage_note=atlas.coverage_note +
        f" Inclui {2 * (len(paths))} trajetos nervosos didáticos bilaterais.",
    )
