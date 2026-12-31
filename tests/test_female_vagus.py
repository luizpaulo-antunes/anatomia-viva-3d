import numpy as np

from anatomia_app.female_vagus import ASSET, load_atlas, trace_catalog


def test_reva_uses_only_complete_measured_tracings_in_original_lps_frame() -> None:
    with np.load(ASSET, allow_pickle=False) as source:
        assert set(source.files) == set(trace_catalog())
        left = source["left-cervical-thoracic-vagus-nerve"]
        right = source["right-cervical-thoracic-vagus-nerve"]
        assert left.shape == (472, 3)
        assert right.shape == (525, 3)
        assert left[:, 0].mean() > right[:, 0].mean()
        for points in source.values():
            assert np.isfinite(points).all()
            # The authors resampled the nerve curves approximately every 0.5 mm.
            # A large jump would draw a spurious connection between different traces.
            assert np.linalg.norm(np.diff(points, axis=0), axis=1).max() < 3.0
    atlas = load_atlas(max_cells_per_structure=2_000)
    assert atlas.structure_count == 44
    assert atlas.anatomical_profile == "feminino"
    assert all(s.system == "Sistema nervoso" for s in atlas.structures)
    assert all(mesh.n_cells > 0 and mesh.is_all_triangles for mesh in atlas.meshes.values())
