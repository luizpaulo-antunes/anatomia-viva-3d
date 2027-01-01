#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
version=$(python -c 'import tomllib; print(tomllib.load(open("pyproject.toml","rb"))["project"]["version"])')
arch=$(python -c 'import platform; print(platform.machine())')
work="build/macos/$arch"
output="$work/dist"
mkdir -p "$work" release
python -m PyInstaller --noconfirm --distpath "$output" --workpath "$work/pyinstaller" packaging/macos/anatomia-viva-3d.spec

stage=$(mktemp -d "$PWD/$work/stage.XXXXXX")
mount=$(mktemp -d)
smoke_home=$(mktemp -d)
mounted=0
cleanup() {
    if [[ "$mounted" == 1 ]]; then hdiutil detach "$mount" -quiet || hdiutil detach "$mount" -force -quiet; fi
    rm -rf "$stage" "$mount" "$smoke_home"
}
trap cleanup EXIT
app="Anatomia Viva 3D.app"
mv "$output/$app" "$stage/$app"
ln -s /Applications "$stage/Applications"
# HFS+ retains bundle symlinks, native signatures and the Applications shortcut.
image="release/AnatomiaViva3D-macOS-$arch-$version.dmg"
hdiutil create -quiet -ov -volname "Anatomia Viva 3D" -fs HFS+ -format UDZO -srcfolder "$stage" "$image"
hdiutil verify -quiet "$image"
hdiutil attach -quiet -nobrowse -readonly -mountpoint "$mount" "$image"
mounted=1
codesign --verify --strict --deep "$mount/$app"
lipo "$mount/$app/Contents/MacOS/AnatomiaViva3D" -verify_arch "$arch"
HOME="$smoke_home" ANATOMIA_3D_QUALIDADE=leve python -c \
    'import sys,subprocess; subprocess.run([sys.argv[1],"--verify-bundle"],check=True,timeout=600)' \
    "$mount/$app/Contents/MacOS/AnatomiaViva3D"
echo "$image"
