import json

import numpy as np

from anatomia_app.female_hand import ASSET, load_atlas


def test_dissected_right_hand_has_separate_measurements_muscle_groups_and_joint_axes():
    raw = json.loads(ASSET.read_text(encoding="utf-8"))
    assert sum(len(g["sites"]) for g in raw["groups"].values()) == 269
    assert raw["groups"]["ECRL"]["sites"][0]["xyz"] == [50.5, -36.8, 2.8]
    assert len(raw["joints"]) == 17
    assert sum(map(len, raw["joints"].values())) == 24
    atlas = load_atlas(max_cells_per_structure=2000)
    assert atlas.anatomical_profile == "feminino" and atlas.structure_count == 68
    assert len([s for s in atlas.structures if s.system == "Sistema muscular"]) == 46
    assert all(m.is_all_triangles and np.isfinite(m.points).all() for m in atlas.meshes.values())
    # Distinct real anatomy in the right anatomical frame: elbow proximal, thumb radial.
    assert atlas.meshes["vu_f_hand_joint_elbow"].center[2] > atlas.meshes["vu_f_hand_joint_wrist"].center[2]
    assert atlas.meshes["vu_f_hand_joint_ip_1"].center[0] < atlas.meshes["vu_f_hand_joint_dip_5"].center[0]
    # The one MC3 source point far outside the hand is retained only in raw measurements.
    assert max(s["xyz"][2] for s in raw["groups"]["FPBd"]["sites"]) > 100.0
    assert atlas.meshes["vu_f_hand_fpbd"].bounds.y_max < 0.02
