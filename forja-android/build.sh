#!/usr/bin/env bash
# Build forja.apk with the bare SDK tools (aapt2, javac, d8, apksigner).
# No Gradle: the app is one Java activity plus the bundled web UI.
#
#   ./build.sh            -> build/forja.apk (debug-signed)
#   ./build.sh install    -> also adb install -r
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(dirname "$HERE")"
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Android/Sdk}}"
BT="$SDK/build-tools/${BUILD_TOOLS:-36.0.0}"
PLATFORM="$SDK/platforms/${PLATFORM:-android-36}/android.jar"
if [ -z "${JAVA_HOME:-}" ]; then
  JAVA_HOME="$(ls -d "$HOME"/.local/jdk/jdk-17* 2>/dev/null | head -1 || true)"
fi
export PATH="$JAVA_HOME/bin:$PATH"
KEYSTORE="${KEYSTORE:-$HOME/.android/debug.keystore}"

for tool in "$BT/aapt2" "$BT/d8" "$BT/apksigner" "$BT/zipalign" "$PLATFORM"; do
  [ -e "$tool" ] || { echo "missing: $tool" >&2; exit 1; }
done
command -v javac >/dev/null || { echo "javac not found; set JAVA_HOME" >&2; exit 1; }

OUT="$HERE/build"
rm -rf "$OUT"
mkdir -p "$OUT/gen" "$OUT/classes" "$OUT/dex" "$OUT/assets/web"

# Assets: the UI, plus the logos and CodeMirror shared with the web workspace.
cp -r "$HERE/web/." "$OUT/assets/web/"
cp -r "$REPO/codecraft/web/logos" "$OUT/assets/web/logos"
mkdir -p "$OUT/assets/web/vendor"
cp -r "$REPO/codecraft/web/vendor/codemirror" "$OUT/assets/web/vendor/codemirror"
cp "$REPO/codecraft/web/py-worker.mjs" "$OUT/assets/web/py-worker.mjs"
mkdir -p "$OUT/assets/web/seed/aws-from-scratch"
cp "$REPO/aws-from-scratch/solutions/iam.py" "$OUT/assets/web/seed/aws-from-scratch/iam.py"
cp "$REPO/codecraft/web/review.js" "$OUT/assets/web/review.js"

"$BT/aapt2" compile --dir "$HERE/res" -o "$OUT/res.zip"
"$BT/aapt2" link -o "$OUT/base.apk" -I "$PLATFORM" \
  --manifest "$HERE/AndroidManifest.xml" -A "$OUT/assets" \
  --java "$OUT/gen" "$OUT/res.zip" --auto-add-overlay ${DEBUG_BUILD:+--debug-mode}

javac -source 17 -target 17 -nowarn -encoding UTF-8 \
  -classpath "$PLATFORM" -d "$OUT/classes" \
  $(find "$HERE/src" "$OUT/gen" -name '*.java')
"$BT/d8" --min-api 26 --lib "$PLATFORM" --output "$OUT/dex" \
  $(find "$OUT/classes" -name '*.class')

cp "$OUT/base.apk" "$OUT/unsigned.apk"
python3 -I -c 'import sys,zipfile; zipfile.ZipFile(sys.argv[1],"a",zipfile.ZIP_DEFLATED).write(sys.argv[2],"classes.dex")' "$OUT/unsigned.apk" "$OUT/dex/classes.dex"
"$BT/zipalign" -f -p 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"

if [ ! -f "$KEYSTORE" ]; then
  keytool -genkeypair -keystore "$KEYSTORE" -storepass android -keypass android \
    -alias androiddebugkey -keyalg RSA -validity 10000 -dname "CN=Android Debug,O=Android,C=US"
fi
"$BT/apksigner" sign --ks "$KEYSTORE" --ks-pass pass:"${KS_PASS:-android}" \
  --ks-key-alias "${KS_ALIAS:-androiddebugkey}" --out "$OUT/forja.apk" "$OUT/aligned.apk"
"$BT/apksigner" verify "$OUT/forja.apk"
rm -f "$OUT/unsigned.apk" "$OUT/aligned.apk" "$OUT/base.apk" "$OUT/res.zip"
echo "built $OUT/forja.apk ($(du -h "$OUT/forja.apk" | cut -f1))"

if [ "${1:-}" = "install" ]; then
  "$SDK/platform-tools/adb" install -r "$OUT/forja.apk"
fi
