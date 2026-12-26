#!/usr/bin/env bash
# Background-listening check on an emulator: start the queue, leave the app, and confirm audio keeps going.
# Usage: ci/bgtest.sh RailwayHistoryBeta.apk out-dir   (PKG env overrides the package name)
set -u
APK="$1"; OUT="$2"; PKG=${PKG:-com.thebadgamer.railhistory.beta}
mkdir -p "$OUT"
adb wait-for-device
adb shell settings put global hide_error_dialogs 1
adb install -r -g "$APK"
adb shell svc wifi disable || true; adb shell svc data disable || true
adb logcat -c
adb shell am start -W -n $PKG/com.railhistory.app.MainActivity --es rh.bgListen tacoma-rail,petaluma-santa-rosa >/dev/null
sleep 12
adb shell input keyevent KEYCODE_HOME; sleep 3
adb exec-out screencap -p > "$OUT/home-while-playing.png"
{
  echo "== after leaving the app (session should be active, state=3 playing)"
  adb shell dumpsys media_session | grep -A12 "RailwayHistoryReadAloud" | grep -E "RailwayHistoryReadAloud|state=|metadata:|active=" | head -6
  adb shell input keyevent KEYCODE_SLEEP; sleep 8
  echo "== screen off"; adb shell dumpsys media_session | grep -A12 "RailwayHistoryReadAloud" | grep -E "state=" | head -2
  adb shell input keyevent KEYCODE_WAKEUP
  adb shell cmd media_session dispatch pause; sleep 2
  echo "== after pause key"; adb shell dumpsys media_session | grep -A12 "RailwayHistoryReadAloud" | grep -E "state=" | head -2
  echo "== foreground service"; adb shell dumpsys activity services $PKG | grep -E "PlaybackService|isForeground" | head -4
} > "$OUT/bg.txt" 2>&1
adb logcat -d -s RHListen:I AndroidRuntime:E chromium:E TextToSpeech:W > "$OUT/listen.txt"; adb shell pidof $PKG >> "$OUT/listen.txt" 2>&1
cat "$OUT/bg.txt" "$OUT/listen.txt"

# Podcast episode: encode a tone with the real AAC encoder, play it in the background player, keep it playing after leaving.
adb shell am force-stop $PKG; adb logcat -c
adb shell am start -W -n $PKG/com.railhistory.app.MainActivity --ez rh.podcastTest true >/dev/null
sleep 10; adb shell input keyevent KEYCODE_HOME; sleep 3
{
  echo "== podcast episode after leaving the app"
  adb shell dumpsys media_session | grep -A12 "RailwayHistoryReadAloud" | grep -E "state=|metadata:" | head -3
  adb shell ls -l /data/data/$PKG/files/podcasts 2>&1 | head -3
} >> "$OUT/bg.txt" 2>&1
adb logcat -d -s RHListen:I AndroidRuntime:E >> "$OUT/listen.txt"
cat "$OUT/bg.txt" "$OUT/listen.txt"
