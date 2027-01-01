import numpy as np
import pytest

from anatomia_app.female_supplements import load_lower_limb_muscles, load_skeleton


@pytest.mark.parametrize(
    ("load", "count", "prefix", "system"),
    [
        (load_skeleton, 143, "female_bonehub_", "Sistema esquelético"),
        (load_lower_limb_muscles, 76, "female_denver_", "Sistema muscular"),
    ],
)
def test_female_reference_is_self_contained(load, count, prefix, system):
    atlas = load(2000)
    assert atlas.structure_count == len(atlas.catalog) == count
    assert set(atlas.catalog) == set(atlas.meshes) == set(atlas.colors)
    for item in atlas.structures:
        assert item.id.startswith(prefix)
        assert item.anatomical_profile == "feminino"
        assert item.system == system
        mesh = atlas.meshes[item.id]
        assert mesh.n_cells and mesh.n_points and np.isfinite(mesh.points).all()
    if load is load_skeleton:
        skull = atlas.meshes["female_bonehub_skull_cranial_maxilla"]
        assert skull.n_cells > 30_000
        assert skull.center[2] > atlas.meshes["female_bonehub_femur_left"].center[2]
    else:
        left = {s.name.removesuffix(" — lado esquerdo") for s in atlas.structures
                if s.name.endswith(" — lado esquerdo")}
        right = {s.name.removesuffix(" — lado direito") for s in atlas.structures
                 if s.name.endswith(" — lado direito")}
        assert left == right
        assert len(left) == 38


def test_bilateral_limb_nerves_use_the_female_skeleton_frame():
    from anatomia_app.references import load_reference

    atlas = load_reference("feminino", "skeleton", None, 2000)
    nerves = [item for item in atlas.structures if item.system == "Sistema nervoso"]
    assert len(nerves) == 78 and atlas.structure_count == 221
    assert set(atlas.meshes) == set(atlas.catalog) == set(atlas.colors)
    for item in nerves:
        assert item.anatomical_profile == "feminino"
        assert dict(item.details)["Representação"].startswith("Trajeto didático")
        side = item.id.rsplit("_", 1)[1]
        mesh = atlas.meshes[item.id]
        assert mesh.n_cells and np.isfinite(mesh.points).all()
        assert (mesh.center[0] > 0.24) == (side == "esquerdo")
    for side in ("esquerdo", "direito"):
        sciatic = atlas.meshes[f"female_nerve_ciatico_{side}"]
        tibial = atlas.meshes[f"female_nerve_tibial_{side}"]
        assert abs(sciatic.bounds[4] - tibial.bounds[5]) < .005


def test_brachial_plexus_encodes_the_bilateral_root_trunk_division_cord_sequence():
    from anatomia_app.female_nerve_branches import plexus_paths

    paths = {item[0]: item[-2:] for item in plexus_paths()}
    assert len(paths) == 17
    for side in (0, 1):
        assert paths["raiz_c5"][side][-1] == paths["tronco_superior"][side][0]
        assert paths["raiz_c6"][side][-1] == paths["tronco_superior"][side][0]
        assert paths["tronco_medio"][side][-1] == paths["div_ant_medio"][side][0]
        assert paths["div_ant_medio"][side][-1] == paths["fasciculo_lateral"][side][0]
        for level in ("superior", "medio", "inferior"):
            assert paths[f"div_post_{level}"][side][-1] == paths["fasciculo_posterior"][side][0]
