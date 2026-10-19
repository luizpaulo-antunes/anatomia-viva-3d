import json
import struct

import numpy as np

from anatomia_app.hra_female import (
    HRA_FILENAME,
    HRA_STRUCTURE_COUNT,
    _accessor,
    _translated_name,
)
from anatomia_app.main_window import anatomical_profile_allows
from anatomia_app.catalog import Structure
from anatomia_app.zanatomy import SOURCE_FILES


def test_full_female_model_is_pinned_as_an_independent_source() -> None:
    source = next(item for item in SOURCE_FILES if item.name == HRA_FILENAME)

    assert HRA_STRUCTURE_COUNT == 888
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


def test_models_never_share_sex_specific_structures() -> None:
    male = Structure("male", "Próstata", "Prostata", "Órgãos e vísceras", "", "", anatomical_profile="masculino")
    female = Structure("female", "Útero", "Uterus", "Órgãos e vísceras", "", "", anatomical_profile="feminino")

    assert anatomical_profile_allows(male, "masculino")
    assert not anatomical_profile_allows(male, "feminino")
    assert anatomical_profile_allows(female, "feminino")
    assert not anatomical_profile_allows(female, "masculino")
