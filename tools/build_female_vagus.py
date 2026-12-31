"""Rebuild the single-subject REVA nerve tracings from the public versioned files."""

import base64
import hashlib
import io
import json
from urllib.parse import quote
from urllib.request import urlopen

import numpy as np

from anatomia_app.female_vagus import ASSET, trace_catalog


ROOT = "https://sparc-prod-aod-discover-publish50-use1.s3.amazonaws.com/543/"
MANIFEST_SHA256 = "7ead61f283d2d1dbc8dcd1dbfa8df8a60c70a22f63995dd41e293f8522e870b8"
PREFIX = "files/primary/sub-SR042/SmoothedCoordinatesData/InSitu/"


def build() -> None:
    with urlopen(ROOT + "manifest.json?versionId=Hf4IAAbv5Ievm0oiosH1HL0LETz_hDfZ", timeout=60) as stream:
        manifest = stream.read()
    if hashlib.sha256(manifest).hexdigest() != MANIFEST_SHA256:
        raise ValueError("Manifesto REVA diferente da versão 1 do conjunto 543")
    expected = trace_catalog()
    arrays = {}
    for file in json.loads(manifest)["files"]:
        path = file["path"]
        key = file["name"].removesuffix(".csv")
        if not path.startswith(PREFIX) or key not in expected:
            continue
        url = ROOT + quote(path) + "?versionId=" + quote(file["s3VersionId"], safe="")
        with urlopen(url, timeout=60) as stream:
            raw = stream.read()
        if key in arrays or hashlib.sha256(raw).digest() != base64.b64decode(file["sha256"]):
            raise ValueError(f"Registro inválido para {key}")
        if raw.splitlines()[0].strip() != b"X,Y,Z":
            raise ValueError(f"Coordenadas sem cabeçalho XYZ: {key}")
        points = np.loadtxt(io.BytesIO(raw), delimiter=",", skiprows=1, dtype=np.float32)
        if points.ndim != 2 or points.shape[1] != 3 or not np.all(np.isfinite(points)):
            raise ValueError(f"Coordenadas inválidas: {key}")
        arrays[key] = points
    if arrays.keys() != expected.keys():
        raise ValueError("Conjunto incompleto de traçados REVA")
    np.savez_compressed(ASSET, **arrays)


if __name__ == "__main__":
    build()
