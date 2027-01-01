"""Generate an offline search catalog from the same loaders used by the desktop UI."""
import argparse
import json
from pathlib import Path

from anatomia_app.references import INDEX_FILE, REFERENCES, load_reference, search_key


def build(data_dir):
    index = {}
    for profile, references in REFERENCES.items():
        index[profile] = {}
        for key, _ in references:
            atlas = load_reference(profile, key, data_dir, 2000)
            index[profile][key] = [
                [s.id, s.name, search_key(" ".join((s.name, s.latin_name, s.system, s.region, dict(s.details).get("Sinônimos", ""))))]
                for s in atlas.structures
            ]
    INDEX_FILE.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path)
    build(parser.parse_args().data_dir)
