#!/usr/bin/env bash
# Emulator screenshots of the real app, for review. Run inside android-emulator-runner.
# Usage: ci/screens.sh RailwayHistory.apk out-dir
set -u
APK="$1"; OUT="$2"
PKG=${PKG:-com.thebadgamer.railhistory}
MAIN="$PKG/com.railhistory.app.MainActivity"
mkdir -p "$OUT"

adb wait-for-device
adb shell settings put global hide_error_dialogs 1
adb shell settings put global window_animation_scale 0
adb shell settings put global transition_animation_scale 0
adb shell settings put global animator_duration_scale 0
adb install -r -g "$APK"
# Keep the update banner out of the pictures: no network on the emulator.
adb shell svc wifi disable || true
adb shell svc data disable || true

shot() { sleep "${2:-3}"; adb exec-out screencap -p > "$OUT/$1.png"; echo "shot $1"; }
places() { adb shell am force-stop $PKG; adb shell am start -W -n $PKG/com.railhistory.app.PlacesActivity "$@" >/dev/null; }
# Taps a dialog button by its text (finds it with uiautomator); does nothing when there is no such dialog.
dismiss_dialog() {
  adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1 || return 0
  local n; n=$(adb shell cat /sdcard/u.xml | tr '>' '\n' | grep -i "text=\"$1\"" | grep -o 'bounds="[^"]*"' | head -1 | grep -o '[0-9]*' | tr '\n' ' ')
  set -- $n
  [ $# -eq 4 ] && adb shell input tap $(( ($1 + $3) / 2 )) $(( ($2 + $4) / 2 ))
  return 0
}
start() { adb shell am force-stop $PKG; adb shell am start -W -n $MAIN "$@" >/dev/null; }

for mode in light dark; do
  if [ $mode = dark ]; then adb shell cmd uimode night yes; else adb shell cmd uimode night no; fi
  sleep 2

  start --ez rh.seed true;                                   shot "$mode-01-home" 5
  adb shell input swipe 540 1700 540 700 300;                shot "$mode-02-home-scrolled" 2
  start --es rh.tab home;  adb shell input tap 810 340;      shot "$mode-03-home-foryou" 3
  start --es rh.tab saved;                                   shot "$mode-04-saved" 3
  adb shell input tap 810 340;                               shot "$mode-04b-saved-lists" 2
  start --es rh.tab search;                                  shot "$mode-05-search-history" 3
  adb shell input tap 540 160; adb shell input text "tram";  shot "$mode-06-search-results" 5
  adb shell input keyevent KEYCODE_BACK
  start --es rh.tab activity;                                shot "$mode-07-activity" 3
  adb shell input swipe 540 1700 540 700 300;                shot "$mode-08-activity-scrolled" 2
  start --es rh.tab places;                                  shot "$mode-09-places" 6
  start --es rh.sheet waverley-route;                        shot "$mode-20-sheet" 4
  start --es rh.open waverley-route --ez rh.tapLink true --es rh.via search
  shot "$mode-21-link-preview" 7
  start --es rh.open plymouth-railways --ez rh.contents true; shot "$mode-22-contents" 7
  start --es rh.open tacoma-rail;                            shot "$mode-23-reader" 6
  start --es rh.open tacoma-rail --ez rh.listen true;        shot "$mode-24-read-aloud" 9
  # Media session check (emulator can only prove the session and key routing, not lock screen or real earbuds).
  { echo "== $mode: after start"; adb shell dumpsys media_session | grep -A12 "RailwayHistoryReadAloud" | grep -E "RailwayHistoryReadAloud|state=|metadata:|active=" | head -6
    adb shell cmd media_session dispatch pause; sleep 2; echo "== $mode: after KEY pause"; adb shell dumpsys media_session | grep -A12 "RailwayHistoryReadAloud" | grep -E "state=" | head -2
    adb shell cmd media_session dispatch play; sleep 2; echo "== $mode: after KEY play"; adb shell dumpsys media_session | grep -A12 "RailwayHistoryReadAloud" | grep -E "state=" | head -2
    adb shell cmd media_session dispatch next; sleep 2; echo "== $mode: after KEY next"; adb shell dumpsys media_session | grep -E "metadata:|description=" | head -4
    echo "== notifications"; adb shell dumpsys notification --noredact | grep -E "pkg=$PKG|Railway History|actions=" | head -6; } >> "$OUT/media.txt" 2>&1
  start --es rh.open tacoma-rail --es rh.find railroad;      shot "$mode-25-find" 8
  adb shell input swipe 540 1700 540 900 600; sleep 20      # a little reading time for the log
  places;                                                    shot "$mode-10-places-map" 6
  places --es focus waverley-route;                          shot "$mode-11-places-focus" 6
  places --es sheet bay-area-peak;                           shot "$mode-12-places-sheet" 6
  places --es mode list;                                     shot "$mode-13-places-list" 5
  places --es q gala;                                        shot "$mode-14-places-search" 5
  places --es focus sf-street-railway;                       shot "$mode-15-places-city" 6
  places --ez street true --es focus sf-street-railway;      shot "$mode-16-street-sf" 8
  places --ez street true --es focus sf-street-railway --ef z 15.2; shot "$mode-17-street-sf-close" 8
  places --es focus great-indian-peninsula --es rl 11110;    shot "$mode-40-gipr-map" 9
  places --es focus great-indian-peninsula --es rl 11110 --es at 18.80,73.40 --ef z 10.5; shot "$mode-41-gipr-bhor-ghat" 9
  places --es focus great-indian-peninsula --es rl 11110 --es at 19.05,72.95 --ef z 10.5; shot "$mode-43-gipr-mumbai" 9
  places --es focus great-indian-peninsula --es rl 11111 --es at 19.05,72.95 --ef z 10.5; shot "$mode-44-gipr-mumbai-popdens" 10
  places --es focus great-indian-peninsula --es rl 00011 --es at 19.6,75.0 --ef z 6.2;  shot "$mode-45-gipr-popdens-wide" 10
  places --es focus great-indian-peninsula --es rl 00000 --es at 19.05,72.95 --ef z 9.0; shot "$mode-46-gipr-route-only" 9
  places --es focus great-indian-peninsula --es rl 11110;    # restore defaults
  adb shell am force-stop $PKG; adb shell am start -W -n $PKG/com.railhistory.app.SettingsActivity >/dev/null; shot "$mode-18-settings" 3
  start --es rh.tab search;                                  shot "$mode-19-search-mic" 3
  start --ez rh.seed true; adb shell input swipe 540 1900 540 500 300; shot "$mode-24-home-did-you-know" 3
done
adb shell cmd uimode night no

# Reading log check: background the reader so its time is written, then dump the log.
adb shell input keyevent KEYCODE_HOME; sleep 2
adb logcat -c
start --ez rh.logVisits true; sleep 3
adb logcat -d -s RHVisits:I > "$OUT/visits.txt"
cat "$OUT/visits.txt"
adb logcat -d -s RHListen:I > "$OUT/listen.txt"; cat "$OUT/listen.txt"
cat "$OUT/media.txt" 2>/dev/null

if [ "${SMOKE_VOICE:-true}" = true ]; then
# Kokoro neural voice smoke test: real download (needs network), checksum verify, skip on re-run,
# load, one synthesis. Emulator speed says little about phone speed. Logged under RHKokoro.
adb shell svc data enable || true; adb shell svc wifi enable || true; sleep 8
adb logcat -c
start --ez rh.kokoroSmoke true
for _ in $(seq 1 60); do sleep 5; adb logcat -d -s RHKokoro:I | grep -qE "pipeline finished|pipeline error|HANG|smoke failed|download result=(Failed|Cancelled)" && break; done
adb logcat -d -s RHKokoro:I > "$OUT/kokoro.txt"; cat "$OUT/kokoro.txt"
# Piper voice smoke test: real download of one British voice, unpack, load, one synthesis.
adb logcat -c
start --ez rh.piperSmoke true
for _ in $(seq 1 120); do sleep 5; adb logcat -d -s RHPiper:I | grep -qE "smoke finished|smoke failed|install result=(Failed|Cancelled)" && break; done
adb logcat -d -s RHPiper:I > "$OUT/piper.txt"; cat "$OUT/piper.txt"
fi
# Live Wikipedia: link preview card, full article, search section (needs the network enabled above).
for mode in light dark; do
  if [ $mode = dark ]; then adb shell cmd uimode night yes; else adb shell cmd uimode night no; fi
  sleep 2
  start --es rh.open bay-area-freight --ez rh.tapWiki true --es rh.via search; shot "$mode-30-wiki-preview" 14
  start --es rh.wikiOpen "Caltrain";                         shot "$mode-31-wiki-article" 16
  adb shell input swipe 540 1700 540 600 300;               shot "$mode-32-wiki-article-scrolled" 2
  start --es rh.wikiOpen "Caltrain" --ez rh.wikiContents true; shot "$mode-33-wiki-contents" 16
  places --es focus humboldt-bay-rails --es at 40.867,-124.083 --ef z 10 --es settlement "Arcata,40.867,-124.083"; sleep 14; dismiss_dialog "NOT NOW"; shot "$mode-34-settlement-arcata" 3
  adb shell input swipe 950 2000 150 2000 250;              shot "$mode-35-settlement-swiped" 3
  places --es focus humboldt-bay-rails --es at 40.867,-124.083 --ef z 10 --es settlement "Arcata,40.867,-124.083" --ei settlementPage 1; sleep 14; dismiss_dialog "NOT NOW"; shot "$mode-36-settlement-article-page" 3
done
adb shell cmd uimode night no
# Reader: Contents jumps (real row tap) on short, long and gallery articles, and the photo viewer (network is on).
adb shell svc data enable || true; adb shell svc wifi enable || true; sleep 6
adb logcat -c
for mode in light dark; do
  if [ $mode = dark ]; then adb shell cmd uimode night yes; else adb shell cmd uimode night no; fi
  sleep 2
  start --es rh.open tacoma-rail --ez rh.contents true;                       shot "$mode-60-contents-open" 6
  start --es rh.open tacoma-rail --ei rh.tocJump 4;                           shot "$mode-61-contents-jump-tacoma" 9
  start --es rh.open us-military-railroads --ei rh.tocJump 9;                 shot "$mode-62-contents-jump-long" 9
  start --es rh.open uganda-railway --ei rh.tocJump 12;                       shot "$mode-63-contents-jump-gallery" 9
  start --es rh.open uganda-railway --ei rh.photo 0;                          shot "$mode-64-photo-viewer" 16
  adb shell input swipe 900 900 150 900 250;                                  shot "$mode-65-photo-viewer-next" 5
  adb shell input tap 540 700; shot "$mode-66-photo-viewer-zoomtap" 2
  adb shell input keyevent KEYCODE_BACK
  # Zoomable schematic maps: Jersey map full screen, then zoomed in with +, then dragged
  start --es rh.open channel-islands-railways --ei rh.map 1;                  shot "$mode-67-map-viewer" 8
  start --es rh.open channel-islands-railways --ei rh.map 1 --ei rh.mapZoom 3; shot "$mode-68-map-zoomed" 9
  adb shell input swipe 700 1100 400 900 300;                                 shot "$mode-69-map-panned" 2
  adb shell input keyevent KEYCODE_BACK
done
adb shell cmd uimode night no
adb logcat -d -s RHReader:I > "$OUT/reader.txt"; cat "$OUT/reader.txt"
# World map tiles: real download of one tile (France) from the mapdata release, kept in the shared folder
# (All files access granted via appops, as the in-app prompt would). Needs network, so it runs after the loop.
adb shell svc data enable || true; adb shell svc wifi enable || true; sleep 8
adb shell appops set --uid $PKG MANAGE_EXTERNAL_STORAGE allow || true
adb logcat -c
places --es focus tacoma-rail --es at 48.85,2.35 --ef z 8.5;  shot "light-50-map-tile-downloading" 6
sleep 60; shot "light-51-map-tile-france" 2
{ adb logcat -d -s RHMap:I; echo "== shared folder"; adb shell ls -la /sdcard/RailwayHistory/maps; echo "== app folder"; adb shell run-as $PKG ls -la files/maps; } > "$OUT/maptiles.txt" 2>&1; cat "$OUT/maptiles.txt"
# Reinstall check: uninstalling and reinstalling must find the tile again without downloading.
adb uninstall $PKG >/dev/null; adb install -r -g "$APK" >/dev/null
adb shell appops set --uid $PKG MANAGE_EXTERNAL_STORAGE allow || true
adb logcat -c
places --es focus tacoma-rail --es at 48.85,2.35 --ef z 8.5;  shot "light-52-map-tile-after-reinstall" 8
{ echo "== after reinstall"; adb logcat -d -s RHMap:I; adb shell ls -la /sdcard/RailwayHistory/maps; } >> "$OUT/maptiles.txt" 2>&1; tail -8 "$OUT/maptiles.txt"
adb shell svc data disable || true; adb shell svc wifi disable || true

adb logcat -d '*:E' | grep -iE "railhistory|AndroidRuntime" > "$OUT/errors.txt" || true
ls -la "$OUT"
