from pathlib import Path
import platform
import sys
import tomllib

from PyInstaller.utils.hooks import collect_all

root = Path(SPECPATH).parents[1]
source = root / "src"
sys.path.insert(0, str(source))
from anatomia_app.hra_female import lod_cache_path as female_cache_path
from anatomia_app.zanatomy import (
    LIGHTWEIGHT_CELL_LIMIT, SOURCE_FILES, SYSTEM_FILES, lod_cache_path, verify_files,
)

atlas = root / "data" / "zanatomy"
verify_files(atlas)
files = [atlas / item.name for item in SOURCE_FILES]
files.extend(lod_cache_path(atlas, item, LIGHTWEIGHT_CELL_LIMIT) for item in SYSTEM_FILES)
files.append(female_cache_path(atlas, LIGHTWEIGHT_CELL_LIMIT))
datas = [(str(path), "data/zanatomy") for path in files]
datas += [(str(source / "anatomia_app" / "data"), "anatomia_app/data")]
datas += [(str(root / name), ".") for name in ("LICENSE", "THIRD_PARTY_LICENSES.md")]
binaries = []
imports = ["DracoPy"]
for module in ("pyvista", "pyvistaqt", "vtkmodules"):
    data, binary, hidden = collect_all(module)
    datas.extend(data)
    binaries.extend(binary)
    imports.extend(hidden)

analysis = Analysis(
    [str(root / "packaging" / "macos" / "launcher.py")],
    pathex=[str(source)], binaries=binaries, datas=datas, hiddenimports=imports,
    excludes=["pytest", "IPython", "jupyter", "notebook"],
)
exe = EXE(
    PYZ(analysis.pure), analysis.scripts, [], exclude_binaries=True,
    name="AnatomiaViva3D", console=False, upx=False, target_arch=platform.machine(),
)
collection = COLLECT(exe, analysis.binaries, analysis.datas, name="AnatomiaViva3D", upx=False)
version = tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"]
app = BUNDLE(
    collection, name="Anatomia Viva 3D.app", bundle_identifier="io.github.luizpaulo-antunes.anatomiaviva3d",
    version=version, info_plist={
        "CFBundleName": "Anatomia Viva 3D",
        "CFBundleShortVersionString": version,
        "LSMinimumSystemVersion": "15.0",
        "NSHighResolutionCapable": True,
        "LSApplicationCategoryType": "public.app-category.education",
    },
)
