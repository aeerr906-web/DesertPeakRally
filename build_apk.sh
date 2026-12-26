#!/usr/bin/env bash
# Builds desert_rally.apk. Run on Linux, macOS or WSL from the project folder.
# Needs: Python 3.13, a JDK, bundletool.jar here, and the Panda3D 1.11 Android arm64 wheel in ./wheels
set -euo pipefail
cd "$(dirname "$0")"

ls wheels/panda3d-1.11*android_arm64*.whl >/dev/null 2>&1 || { echo "Missing Android wheel in ./wheels"; exit 1; }
[ -f bundletool.jar ] || { echo "Missing bundletool.jar"; exit 1; }
command -v keytool >/dev/null || { echo "Install a JDK first"; exit 1; }

python3.13 -m venv .venv
. .venv/bin/activate
pip install setuptools
pip install --pre --extra-index-url https://archive.panda3d.org/ panda3d

rm -rf build dist
python setup.py bdist_apps

# Test-only signing key, created once
[ -f debug.ks ] || keytool -genkeypair -keystore debug.ks -alias androiddebugkey \
    -storepass android -keypass android -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=Android Debug"

AAB=$(ls dist/*.aab | head -n 1)
java -jar bundletool.jar build-apks --bundle="$AAB" --output=dist/game.apks --mode=universal \
    --ks=debug.ks --ks-key-alias=androiddebugkey --ks-pass=pass:android --key-pass=pass:android
unzip -o dist/game.apks universal.apk -d dist
mv dist/universal.apk desert_rally.apk
echo "Done: desert_rally.apk"
