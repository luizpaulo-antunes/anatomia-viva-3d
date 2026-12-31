import numpy as np

from anatomia_app.ct_viewer import DATA, VOLUMES, section
from anatomia_app.references import REFERENCES, reference_index, search_key


def test_orthogonal_sections_keep_left_posterior_and_superior_orientation():
    volume = np.arange(3 * 4 * 5).reshape(3, 4, 5)
    axial = section(volume, "Axial", 2)
    coronal = section(volume, "Coronal", 1)
    sagittal = section(volume, "Sagital", 0)
    assert axial.shape == (4, 3) and axial[-1, -1] == volume[-1, -1, 2]
    assert coronal.shape == (5, 3) and coronal[0, 0] == volume[0, 1, -1]
    assert sagittal.shape == (5, 4) and sagittal[0, -1] == volume[0, -1, -1]


def test_whole_body_volume_includes_head_trunk_legs_and_feet():
    with np.load(DATA / VOLUMES[0][1], allow_pickle=False) as data:
        hu = data["hu"]
        assert hu.dtype == np.int16
        assert hu.shape == (192, 192, 434)
        np.testing.assert_allclose(data["spacing_m"], [.0025, .0025, .004])
        for level in (8, 75, 220, 330, 416):
            assert np.count_nonzero(hu[:, :, level] > 250) > 20
        assert np.count_nonzero(hu[:, :, 320] < -600) > 300


def test_multireference_search_matches_actual_scene_ids_and_separates_bodies():
    index = reference_index()
    for profile, refs in REFERENCES.items():
        assert set(index[profile]) == {key for key, _ in refs}
        for rows in index[profile].values():
            assert rows
            assert len({identifier for identifier, _, _ in rows}) == len(rows)
    female = index["feminino"]
    assert any(row[0] == "female_ct_liver" and search_key("fígado") in row[2] for row in female["ct"])
    assert all(not row[0].startswith("female_") for rows in index["masculino"].values() for row in rows)


def test_face_volume_registered_to_whole_body_in_superior_inferior_axis():
    with np.load(DATA / VOLUMES[0][1]) as body, np.load(DATA / VOLUMES[2][1]) as head:
        assert head["hu"].shape == (256, 256, 225)
        np.testing.assert_allclose(head["spacing_m"], .001)
        body_top = body["origin_m"][2] + 433 * body["spacing_m"][2]
        head_top = head["origin_m"][2] + 224 * head["spacing_m"][2]
        np.testing.assert_allclose(body_top, head_top)
        assert np.count_nonzero(head["hu"][:, :, 110] > 300) > 1000
