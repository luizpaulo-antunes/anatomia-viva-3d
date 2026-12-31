"""Extract Suppl2.docx from https://doi.org/10.6084/m9.figshare.4434791.v1."""

import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


SOURCE_SHA256 = "08c6f55d0428ba584b56f198d4911d4839cd7651dc3aba32841e229760a4e64b"
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "src/anatomia_app/data/female_hand_vu.json"


def rows(table):
    for row in table.findall("w:tr", NS):
        yield ["".join(node.text or "" for node in cell.findall(".//w:t", NS)).strip()
               for cell in row.findall("w:tc", NS)]


def extract(source: Path) -> dict:
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Expected the original Suppl2.docx from Figshare file 7162265")
    with zipfile.ZipFile(source) as archive:
        doc = ET.fromstring(archive.read("word/document.xml"))
    tables = doc.findall(".//w:tbl", NS)
    joints = {}
    for joint, axis, *values in list(rows(tables[2]))[2:]:
        if joint:
            axes = joints[joint] = []
        axes.append({"name": axis, "direction": list(map(float, values[:3])),
                     "pivot": list(map(float, values[4:7]))})
    groups = {}
    for name, abbreviation, role, segment, x, y, z, note in list(rows(tables[6]))[2:]:
        if not segment:
            continue  # subsection heading
        if name:
            # A few cells repeat the abbreviation in adjacent formatting runs.
            code = abbreviation.split()[0]
            if code.startswith("FPBs"):
                code = "FPBs"
            elif code.startswith("OPP"):
                code = "OPP"
            elif code.startswith("AdPt"):
                code = "AdPt"
            group = groups[code] = {"source_name": name, "sites": []}
        if x == "x":
            continue  # author explicitly reports a missing measurement
        group["sites"].append({"role": role, "segment": segment,
                               "xyz": list(map(float, (x, y, z))), "note": note})
    return {"groups": groups, "joints": joints}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, nargs="?", default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    args.output.write_text(json.dumps(extract(args.source), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
