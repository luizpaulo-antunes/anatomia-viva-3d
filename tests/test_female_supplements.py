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
