from pathlib import Path

import numpy as np
import pytest

from anatomia_app import female_ct


@pytest.fixture(scope="module")
def atlas():
    return female_ct.load_atlas()


def test_segmented_female_case(atlas):
    assert atlas.anatomical_profile == "feminino"
    assert atlas.structure_count == 113
    assert atlas.meshes.keys() == atlas.colors.keys()
    assert all(mesh.n_cells >= 4 for mesh in atlas.meshes.values())
    assert not any("prostate" in key or "cyst" in key for key in atlas.meshes)
    assert len({piece.system for piece in atlas.structures}) == 6
    for side in ("left", "right"):
        assert "porção proximal" in atlas.catalog[f"female_ct_femur_{side}"].name
        assert ("Máscara original", f"kidney_{side}") in atlas.catalog[f"female_ct_kidney_{side}"].details


def test_original_ct_coordinate_frame_matches_surfaces(atlas):
    path = Path(female_ct.__file__).with_name("data") / "female_ct_sections.npz"
    with np.load(path, allow_pickle=False) as source:
        hu = source["hu"]
        origin, spacing = source["origin_m"], source["spacing_m"]
    assert hu.shape == (160, 160, 271) and hu.dtype == np.int16
    np.testing.assert_allclose(spacing, 0.003)
    assert np.min(hu) <= -1000 and np.max(hu) >= 1500
    for mesh in atlas.meshes.values():
        indices = (mesh.points - origin) / spacing
        assert np.all(indices >= -1) and np.all(indices <= np.array(hu.shape))
    for part in ("kidney", "femur", "gluteus_medius"):
        assert atlas.meshes[f"female_ct_{part}_left"].center[0] > atlas.meshes[f"female_ct_{part}_right"].center[0]
    for part, limits in {"lung_lower_lobe_left": (-1000, -500),
                         "lung_lower_lobe_right": (-1000, -500), "liver": (15, 100)}.items():
        center = atlas.meshes[f"female_ct_{part}"].center
        voxel = np.rint((center - origin) / spacing).astype(int)
        assert limits[0] <= hu[tuple(voxel)] <= limits[1]


def test_light_mode_preserves_ct_catalog(atlas):
    light = female_ct.load_atlas(max_cells_per_structure=2000)
    assert light.meshes.keys() == atlas.meshes.keys()
    assert all(4 <= mesh.n_cells <= 2000 for mesh in light.meshes.values())
    assert light.meshes["female_ct_liver"].n_cells < atlas.meshes["female_ct_liver"].n_cells


def test_musclemap_adds_bilateral_meshes_in_the_native_female_ct_frame():
    from anatomia_app.references import load_reference

    reference = load_reference("feminino", "ct", None, 2000)
    assert reference.structure_count == 145
    muscles = [item for item in reference.structures if item.id.startswith("female_musclemap_")]
    assert len(muscles) == 32
    for item in muscles:
        assert item.anatomical_profile == "feminino" and reference.meshes[item.id].n_cells
    for key in (210, 211, 212, 214):
        left = reference.meshes[f"female_musclemap_{key}1"]
        right = reference.meshes[f"female_musclemap_{key}2"]
        assert left.center[0] > 0 > right.center[0]
        for mesh, side in ((left, "left"), (right, "right")):
            scapula = reference.meshes[f"female_ct_scapula_{side}"]
            assert np.linalg.norm(np.array(mesh.center) - scapula.center) < .15
