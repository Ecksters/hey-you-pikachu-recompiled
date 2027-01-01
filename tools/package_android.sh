#!/bin/sh
# Pack build/android/libmain.so + SDL + the Java side (android/) into a signed APK without
# Gradle: aapt2 (resources + manifest), javac + d8 (classes.dex), zipalign, apksigner.
#   tools/package_android.sh        -> build/android/HeyYouPikachu.apk
# Include offline speech assets. The player supplies their own ROM.
set -eu
python -I tools/check_runtime_build.py build/android/libmain.so
SDK=${ANDROID_SDK:-"$LOCALAPPDATA/Android/Sdk"}
NDK=${ANDROID_NDK:-$SDK/ndk/27.1.12297006}
BT=$SDK/build-tools/36.1.0
JAR=$SDK/platforms/android-35/android.jar
JDK=${JAVA_HOME:?Set JAVA_HOME to JDK 21}
KEYSTORE=${HYP_KEYSTORE:?Set HYP_KEYSTORE to your release keystore}
: "${HYP_STORE_PASS:?Set HYP_STORE_PASS}" "${HYP_KEY_ALIAS:?Set HYP_KEY_ALIAS}"
export HYP_KEY_PASS="${HYP_KEY_PASS:-$HYP_STORE_PASS}"
STRIP=$NDK/toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-strip.exe
CXXSHARED=$NDK/toolchains/llvm/prebuilt/windows-x86_64/sysroot/usr/lib/aarch64-linux-android/libc++_shared.so
OUT=$(mktemp -d build/android/apk.XXXXXX)
mkdir -p "$OUT/res" "$OUT/gen" "$OUT/classes" "$OUT/assets" "$OUT/lib/arm64-v8a"

# Resources + manifest
"$BT/aapt2.exe" compile --dir android/res -o "$OUT/res/res.zip"
mkdir -p "$OUT/assets/zipformer"
tr -d '\r' < tools/voice-files.txt | while read -r file; do
    cp "build/android/data/models/zipformer/$file" "$OUT/assets/zipformer/"
done
cp COPYING "$OUT/assets/"
cp -R src/vru/zipformer/licenses "$OUT/assets/"
cp build/android/android/gliden64/LICENSE-GLideN64.txt android/LICENSE-Turnip.txt build/android/turnip/LICENSE-*.txt "$OUT/assets/licenses/"
cp build/android/turnip/libturnip.so "$OUT/lib/arm64-v8a/"
"$BT/aapt2.exe" link -o "$OUT/base.apk" -I "$JAR" --manifest android/AndroidManifest.xml \
    --rename-manifest-package io.github.ecksters.heyyoupikachu --java "$OUT/gen" -A "$OUT/assets" -0 bin --min-sdk-version 26 --target-sdk-version 35 \
    "$OUT/res/res.zip"

# Java: SDL's activity classes + ours
SDLJAVA=android/third_party/SDL2/android-project/app/src/main/java
# Apply API 34 receiver rules to the staged SDL 2.30.3 sources only.
cp -R "$SDLJAVA" "$OUT/sdl"
git apply --directory="$OUT/sdl" android/sdl2-hid-api34.patch
find "$OUT/sdl" android/src "$OUT/gen" -name "*.java" | while read -r f; do cygpath -m "$f"; done > "$OUT/sources.txt"
"$JDK/bin/javac.exe" --release 11 -nowarn -classpath "$JAR" -d "$OUT/classes" @"$OUT/sources.txt"
CLASSES=$(cd "$OUT/classes" && find . -name "*.class" | sed 's|^\./||')
(cd "$OUT/classes" && "$JDK/bin/java.exe" -cp "$BT/lib/d8.jar" com.android.tools.r8.D8 --release --min-api 26 --lib "$(cygpath -w "$JAR")" --output .. $CLASSES)

# Native libraries (stripped of debug info)
for so in build/android/libmain.so build/android/libSDL2.so build/android/libmain_hook.so build/android/libhook_impl.so build/android/voice/lib/libonnxruntime.so build/android/voice/lib/libsherpa-onnx-c-api.so "$CXXSHARED"; do
    "$STRIP" --strip-unneeded -o "$OUT/lib/arm64-v8a/$(basename "$so")" "$so"
done

# Assemble, align, sign
python -I tools/apk_add.py "$OUT/base.apk" "$OUT/unsigned.apk" "$OUT/classes.dex" "$OUT/lib"
"$BT/zipalign.exe" -f -p 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
APK=build/android/HeyYouPikachu.apk
"$JDK/bin/java.exe" -jar "$BT/lib/apksigner.jar" sign --ks "$(cygpath -w "$KEYSTORE")" \
    --ks-pass env:HYP_STORE_PASS --ks-key-alias "$HYP_KEY_ALIAS" --key-pass env:HYP_KEY_PASS \
    --out "$APK" "$OUT/aligned.apk"
"$JDK/bin/java.exe" -jar "$BT/lib/apksigner.jar" verify --verbose "$APK"
ls -la "$APK"
