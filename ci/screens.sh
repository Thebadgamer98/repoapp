#!/usr/bin/env bash
# Emulator screenshots of the real app, for review. Run inside android-emulator-runner.
# Usage: ci/screens.sh RailwayHistory.apk out-dir
set -u
APK="$1"; OUT="$2"
PKG=com.thebadgamer.railhistory
MAIN="$PKG/com.railhistory.app.MainActivity"
mkdir -p "$OUT"

adb wait-for-device
adb shell settings put global window_animation_scale 0
adb shell settings put global transition_animation_scale 0
adb shell settings put global animator_duration_scale 0
adb install -r -g "$APK"
# Keep the update banner out of the pictures: no network on the emulator.
adb shell svc wifi disable || true
adb shell svc data disable || true

shot() { sleep "${2:-3}"; adb exec-out screencap -p > "$OUT/$1.png"; echo "shot $1"; }
places() { adb shell am force-stop $PKG; adb shell am start -W -n $PKG/com.railhistory.app.PlacesActivity "$@" >/dev/null; }
start() { adb shell am force-stop $PKG; adb shell am start -W -n $MAIN "$@" >/dev/null; }

for mode in light dark; do
  if [ $mode = dark ]; then adb shell cmd uimode night yes; else adb shell cmd uimode night no; fi
  sleep 2

  start;                                                     shot "$mode-01-feed" 4
  adb shell input swipe 540 1700 540 700 300;                shot "$mode-02-feed-scrolled" 2
  start --es rh.sheet waverley-route;                        shot "$mode-03-sheet-longpress" 4
  start --es rh.open waverley-route --ez rh.tapLink true --es rh.via search
  shot "$mode-04-link-preview" 7
  adb shell input swipe 540 1500 540 300 400;                shot "$mode-05-link-preview-expanded" 2
  start --es rh.open plymouth-railways --ez rh.contents true; shot "$mode-06-contents" 7
  start --es rh.open tacoma-rail;                            shot "$mode-07-reader" 6
  adb shell input swipe 540 1700 540 900 600; sleep 20      # a little reading time for the log
  places;                                                    shot "$mode-10-places-map" 6
  places --es focus waverley-route;                          shot "$mode-11-places-focus" 6
  places --es sheet bay-area-peak;                           shot "$mode-12-places-sheet" 6
  places --es mode list;                                     shot "$mode-13-places-list" 5
  places --es q gala;                                        shot "$mode-14-places-search" 5
  places --es focus sf-street-railway;                       shot "$mode-15-places-city" 6
done
adb shell cmd uimode night no

# Reading log check: background the reader so its time is written, then dump the log.
adb shell input keyevent KEYCODE_HOME; sleep 2
adb logcat -c
start --ez rh.logVisits true; sleep 3
adb logcat -d -s RHVisits:I > "$OUT/visits.txt"
cat "$OUT/visits.txt"
adb logcat -d '*:E' | grep -iE "railhistory|AndroidRuntime" > "$OUT/errors.txt" || true
ls -la "$OUT"
