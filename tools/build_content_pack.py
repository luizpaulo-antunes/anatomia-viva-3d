from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

import numpy as np

from anatomia_app.female_ct import SOURCE as CT_SOURCE
from anatomia_app.female_hand import SOURCE as HAND_SOURCE
from anatomia_app.hra_female import HRA_STRUCTURE_COUNT
from anatomia_app.zanatomy import SOURCE_FILES, STRUCTURE_COUNT, verify_files


REPOSITORY = "luizpaulo-antunes/anatomia-viva-3d"
NLM_SOURCE = "https://www.nlm.nih.gov/research/visible/visible_human.html"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while block := source.read(1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


def coverage_metadata(resources: Path) -> dict:
    index = json.loads((resources / "reference_index.json").read_text(encoding="utf-8"))
    names = {
        "masculino": {"primary": "Z-Anatomy", "skin": "HRA skin-male"},
        "feminino": {"primary": "HRA", "skeleton": "BoneHub e trajetos didáticos de nervos", "muscles": "Denver",
                     "vagus": "REVA", "ct": "TotalSegmentator s1380", "hand": "VU hand"},
    }
    references = {
        profile: {names[profile][key]: len(items) for key, items in entries.items()}
        for profile, entries in index.items()
    }
    volumes = {}
    for name, filename, source in (
        ("Visible Human Female", "nlm_visible_female_ct.npz", NLM_SOURCE),
        ("Visible Human Female head", "nlm_visible_female_head.npz", NLM_SOURCE),
        ("TotalSegmentator s1380", "female_ct_sections.npz", CT_SOURCE),
    ):
        with np.load(resources / filename, allow_pickle=False) as volume:
            volumes[name] = {
                "source": source, "profile": "feminino", "file": filename,
                "axial_slices": volume["hu"].shape[2],
                "spacing_mm": (volume["spacing_m"] * 1000).tolist(),
            }
    return {
        "references": references,
        "selectable_entries_by_profile": {
            profile: sum(counts.values()) for profile, counts in references.items()
        },
        "counting_note": "Itens selecionáveis por referência. Uma estrutura pode aparecer em várias "
                         "referências. Planos tomográficos são contabilizados separadamente.",
        "volumes": volumes,
        "reference_sources": {"TotalSegmentator s1380": CT_SOURCE, "VU hand": HAND_SOURCE},
    }


def build(version: str, output_dir: Path, release_tag: str) -> tuple[Path, Path]:
    project_root = Path(__file__).resolve().parents[1]
    atlas_dir = project_root / "data" / "zanatomy"
    verify_files(atlas_dir)
    expected = [atlas_dir / item.name for item in SOURCE_FILES]
    metadata_file = atlas_dir / "atlas.json"
    if metadata_file.is_file():
        expected.append(metadata_file)
    expected.extend(sorted(atlas_dir.glob("lod-v*-*.npz")))

    output_dir.mkdir(parents=True, exist_ok=True)
    archive = output_dir / f"AnatomiaViva3D-Content-{version}.zip"
    resources = project_root / "src" / "anatomia_app" / "data"
    metadata = {
        "schema_version": 2,
        "content_version": version,
        "atlas_version": "2026.09",
        "structure_count": STRUCTURE_COUNT,
        "female_structure_count": HRA_STRUCTURE_COUNT,
        "models": ("masculino", "feminino"),
        **coverage_metadata(resources),
    }
    with zipfile.ZipFile(
        archive,
        "w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=6,
    ) as bundle:
        bundle.writestr("content.json", json.dumps(metadata, ensure_ascii=False, indent=2) + "\n")
        for path in expected:
            bundle.write(path, f"zanatomy/{path.name}")
        for path in sorted(resources.iterdir()):
            if path.is_file():
                bundle.write(path, f"anatomia_app/data/{path.name}")
        bundle.write(project_root / "THIRD_PARTY_LICENSES.md", "THIRD_PARTY_LICENSES.md")

    manifest = {
        **metadata,
        "archive_url": (
            f"https://github.com/{REPOSITORY}/releases/download/{release_tag}/"
            f"{archive.name}"
        ),
        "archive_sha256": sha256(archive),
        "archive_size": archive.stat().st_size,
    }
    manifest_path = output_dir / "anatomia-content.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return archive, manifest_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Gera o pacote atualizável de anatomia.")
    parser.add_argument("--version", required=True)
    parser.add_argument("--release-tag")
    parser.add_argument("--output", type=Path, default=Path("release"))
    args = parser.parse_args()
    release_tag = args.release_tag or f"v{args.version}"
    archive, manifest = build(args.version, args.output, release_tag)
    print(f"Pacote de conteúdo: {archive}")
    print(f"Manifesto: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
