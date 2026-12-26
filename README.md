# Desert Peak Rally

## Play on a computer (offline once installed)
    pip install panda3d
    python main.py
Arrow keys, or click and hold the on-screen buttons.

## Build the Android APK (experimental)
On Linux, macOS or WSL:
1. Install Python 3.13 and a JDK.
2. Download bundletool from https://github.com/google/bundletool/releases and save it here as `bundletool.jar`.
3. Put the Panda3D 1.11 **Android arm64** wheel in `wheels/`. Download links are in
   https://discourse.panda3d.org/t/deployment-for-android/28226
4. Run `bash build_apk.sh`, which creates `desert_rally.apk`.
5. Install with `adb install desert_rally.apk`, and play in landscape.

If it crashes, run `adb logcat 'Panda3D:V' 'Python:V' '*:F'`.

Official guide: https://docs.panda3d.org/1.11/python/distribution/building-for-android

**Touch limitation:** the Android port may report only one finger at a time.
Turn on AUTO GAS in the menu to steer with one thumb.
