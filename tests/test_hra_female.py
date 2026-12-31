import json
import struct

import numpy as np

from anatomia_app.hra_female import (
    HRA_FILENAME,
    HRA_EXCLUDED_GESTATIONAL_COUNT,
    HRA_SOURCE_STRUCTURE_COUNT,
    HRA_STRUCTURE_COUNT,
    _accessor,
    _has_ancestor_named,
    _hra_cell_limit,
    lod_cache_path,
    _translated_name,
)
from anatomia_app.main_window import (
    anatomical_profile_allows,
    structure_is_visible_by_default,
)
from anatomia_app.catalog import Structure
from anatomia_app.zanatomy import SOURCE_FILES


def test_full_female_model_is_pinned_as_an_independent_source() -> None:
    source = next(item for item in SOURCE_FILES if item.name == HRA_FILENAME)

    assert HRA_SOURCE_STRUCTURE_COUNT == 888
    assert HRA_EXCLUDED_GESTATIONAL_COUNT == 8
    assert HRA_STRUCTURE_COUNT == 949
    assert source.size == 211_624_968
    assert source.sha256 == "472567a56896b9b7890508da6501fbf858e56aaa30745365f7a71ade782b529c"
    assert "humanatlas.io" in source.url


def test_uncompressed_gltf_accessor_honors_offsets_and_stride() -> None:
    payload = struct.pack("<ffffffff", 99.0, 1.0, 2.0, 3.0, 88.0, 4.0, 5.0, 6.0)
    document = {
        "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(payload), "byteStride": 16}],
        "accessors": [{"bufferView": 0, "byteOffset": 4, "componentType": 5126, "count": 2, "type": "VEC3"}],
    }

    values = _accessor(document, payload, 0)

    assert values.dtype == np.float32
    assert values.tolist() == [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]


def test_female_terms_are_presented_in_portuguese() -> None:
    name, latin, ta2 = _translated_name("uterine cervix", {})

    assert name == "Colo do útero"
    assert "não associado" in latin
    assert ta2 == ""


def test_gestational_reference_descendants_are_detected() -> None:
    document = {
        "nodes": [
            {"name": "root", "children": [1]},
            {"name": "VH_F_placenta", "children": [2]},
            {"name": "VH_F_amnion", "mesh": 0},
        ]
    }
    parents = {1: 0, 2: 1}

    assert _has_ancestor_named(document, parents, 2, "VH_F_placenta")
    assert not _has_ancestor_named(document, parents, 2, "VH_F_skin_of_body")


def test_models_never_share_sex_specific_structures() -> None:
    male = Structure("male", "Próstata", "Prostata", "Órgãos e vísceras", "", "", anatomical_profile="masculino")
    female = Structure("female", "Útero", "Uterus", "Órgãos e vísceras", "", "", anatomical_profile="feminino")

    assert anatomical_profile_allows(male, "masculino")
    assert not anatomical_profile_allows(male, "feminino")
    assert anatomical_profile_allows(female, "feminino")
    assert not anatomical_profile_allows(female, "masculino")


def test_female_overview_starts_with_the_body_surface_only() -> None:
    surface = Structure(
        "skin",
        "Contorno corporal",
        "Cutis",
        "Órgãos e vísceras",
        "",
        "",
        anatomical_profile="feminino",
        is_body_surface=True,
    )

    assert anatomical_profile_allows(surface, "feminino")
    assert structure_is_visible_by_default(surface, "feminino", exterior=True)
    organ = Structure("utero", "Útero", "Uterus", "Órgãos e vísceras", "", "", anatomical_profile="feminino")
    assert not structure_is_visible_by_default(organ, "feminino", exterior=True)


def test_lightweight_skin_keeps_a_whole_body_budget_and_rejects_old_cache(tmp_path) -> None:
    # Only the continuous body surface needs the larger budget.
    assert _hra_cell_limit("VH_F_skin", 2000) == 98_304
    assert _hra_cell_limit("VH_F_retina_R", 2000) == 2000
    assert _hra_cell_limit("VH_F_skin", None) is None
    assert _hra_cell_limit("VH_F_skin", 150_000) == 150_000
    assert lod_cache_path(tmp_path, 2000).name != "lod-v1-hra-female-v1.5-2000.npz"


def test_native_female_additions_keep_oral_laterality_and_disc_levels_aligned():
    from anatomia_app.hra_female_supplement import load_parts

    parts = list(load_parts(None, {}))
    assert len(parts) == 69
    assert all(item.anatomical_profile == "feminino" and mesh.n_cells > 0 for item, mesh, _ in parts)
    by_id = {item.id.removeprefix("hra_f_v110_"): mesh for item, mesh, _ in parts}
    discs = [key for key in by_id if key.startswith("intervertebral_disk_of_")]
    assert len(discs) == 24
    for disc in discs:
        centre = by_id["nucleus_pulposus_of_" + disc].center
        bounds = np.asarray(by_id[disc].bounds).reshape((3, 2))
        assert np.all(centre >= bounds[:, 0]) and np.all(centre <= bounds[:, 1])
    assert by_id["intervertebral_disk_of_axis"].center[2] > by_id["intervertebral_disk_of_fifth_lumbar_vertebra"].center[2]
    assert by_id["parotid_gland_L"].center[0] > 0 > by_id["parotid_gland_R"].center[0]
    assert 0.65 < by_id["set_of_lower_jaw_teeth"].center[2] < by_id["set_of_upper_jaw_teeth"].center[2] < 0.75
