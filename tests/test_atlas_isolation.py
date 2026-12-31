from dataclasses import replace

import pyvista as pv
import pytest

from anatomia_app.atlas import AtlasModel
from anatomia_app.catalog import Structure
from anatomia_app.zanatomy import SOURCE_FILES, _structure, ta2_rows


def test_ordinary_z_anatomy_bones_belong_to_male_atlas():
    skeletal = next(source for source in SOURCE_FILES if source.name == "skeletal.glb")
    femur = _structure(skeletal, "Femur.l", {}, {}, {})
    assert femur.anatomical_profile == "masculino"


@pytest.mark.parametrize("other", ["feminino", "comum"])
def test_mixed_scene_is_rejected_even_with_distinct_identifiers(other):
    male = Structure("m", "Fêmur", "Femur", "Ossos", "", "", anatomical_profile="masculino")
    second = replace(male, id="f", anatomical_profile=other)
    with pytest.raises(ValueError, match="único modelo"):
        AtlasModel(
            meshes={"m": pv.PolyData(), "f": pv.PolyData()},
            structures=(male, second), label="Teste", version="1",
            source="", license_name="", attribution="", revision="", coverage_note="",
        )


def test_terminology_preserves_distinct_ids_with_same_english_label(tmp_path):
    table = tmp_path / "TA2.csv"
    table.write_text('TA2ID;English;Latin;Portugues\n1;One;I;Um\n2;One;II;Dois\n', encoding="utf-8")
    assert [row["TA2ID"] for row in ta2_rows(table)] == ["1", "2"]
