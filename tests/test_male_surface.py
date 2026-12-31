import numpy as np

from anatomia_app.male_surface import load_atlas


def test_standalone_male_surface_in_both_render_modes() -> None:
    detailed = load_atlas()
    light = load_atlas(max_cells_per_structure=2_000)
    for atlas in (detailed, light):
        structure, = atlas.structures
        assert atlas.anatomical_profile == "masculino"
        assert structure.is_body_surface
        mesh = atlas.meshes[structure.id]
        assert mesh.n_open_edges == 0
        assert np.allclose(np.linalg.norm(mesh.point_normals, axis=1), 1.0)
        assert 1.82 < mesh.bounds.z_max - mesh.bounds.z_min < 1.83
    assert detailed.meshes["hra_m_skin"].n_cells == 829_184
    assert light.meshes["hra_m_skin"].n_cells == 98_304
    assert np.allclose(
        detailed.meshes["hra_m_skin"].bounds,
        light.meshes["hra_m_skin"].bounds,
        atol=0.0001,
    )
