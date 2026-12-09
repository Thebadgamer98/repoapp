#!/usr/bin/env bash
# "Download all map data" must keep going with the app closed. Run inside android-emulator-runner.
# Usage: ci/mapdl.sh RailwayHistory.apk out-dir   (writes out-dir/mapdl.txt; always exits 0, results are PASS/FAIL lines)
set -u
APK="$1"; OUT="$2"; PKG=com.thebadgamer.railhistory
mkdir -p "$OUT"; R="$OUT/mapdl.txt"; : > "$R"
log() { echo "$*" | tee -a "$R"; }
MAPS=/sdcard/RailwayHistory/maps
kb() { adb shell "du -sk $MAPS 2>/dev/null" | tr -d '\r' | cut -f1 | head -1; }
grew() {   # grew LABEL SECONDS  -> PASS when the folder grew in that time
  local a b; a=$(kb); sleep "$2"; b=$(kb); a=${a:-0}; b=${b:-0}
  if [ "$b" -gt "$a" ]; then log "PASS $1 (${a}kB -> ${b}kB in $2 s)"; return 0; else log "FAIL $1 (${a}kB -> ${b}kB in $2 s)"; return 1; fi
}
stalled() {  # stalled LABEL SECONDS -> PASS when it did NOT grow
  local a b; a=$(kb); sleep "$2"; b=$(kb); a=${a:-0}; b=${b:-0}
  if [ "$b" -le "$a" ]; then log "PASS $1 (stayed at ${b}kB)"; else log "FAIL $1 (${a}kB -> ${b}kB)"; fi
}
pid() { adb shell pidof $PKG | tr -d '\r'; }

adb wait-for-device
adb shell settings put global hide_error_dialogs 1
adb install -r -g "$APK" >/dev/null
adb shell appops set --uid $PKG MANAGE_EXTERNAL_STORAGE allow || true
adb shell pm grant $PKG android.permission.POST_NOTIFICATIONS || true
adb shell svc wifi enable || true; adb shell svc data enable || true; sleep 8
adb shell rm -rf "$MAPS" || true
# Throttle the emulated network (about 48 kB/s) so the 229 MB download cannot finish before every scenario has been tried.
adb emu network speed umts || true; adb emu network delay none || true
adb logcat -c

log "== 1. start (Settings hook), then wait for first tiles"
adb shell am start -W -n $PKG/com.railhistory.app.SettingsActivity --ez rh.mapdl true >/dev/null
for _ in $(seq 1 30); do sleep 5; [ "$(kb || echo 0)" -gt 600 ] 2>/dev/null && break; done
adb exec-out screencap -p > "$OUT/mapdl-1-settings.png"
grew "download running after start" 15
adb shell dumpsys notification --noredact | grep -E "pkg=$PKG|Railway History map data|actions=|progress" | head -8 | tee -a "$R"

log "== 2. app closed: Home, then swipe it out of Recents"
adb shell input keyevent KEYCODE_HOME; sleep 2
adb shell input keyevent KEYCODE_APP_SWITCH; sleep 2
adb exec-out screencap -p > "$OUT/mapdl-2-recents.png"
adb shell input swipe 540 1200 540 100 250; sleep 3
adb shell input keyevent KEYCODE_HOME; sleep 2
log "process after swipe: pid=$(pid)"
grew "keeps downloading after the app is swiped away" 25

log "== 3. screen off"
adb shell input keyevent KEYCODE_SLEEP; sleep 2
grew "keeps downloading with the screen off" 25
adb shell input keyevent KEYCODE_WAKEUP; adb shell input keyevent KEYCODE_HOME; sleep 2

log "== 4. process killed (as the system does under memory pressure)"
P=$(pid); log "killing pid $P"
adb shell "kill -9 $P" || adb shell am crash $PKG
sleep 3; log "pid right after kill: '$(pid)'"
for _ in $(seq 1 12); do sleep 5; [ -n "$(pid)" ] && break; done
log "pid after waiting: '$(pid)'"
grew "download resumes by itself after the process was killed" 40

log "== 5. connection lost, then back"
adb shell svc wifi disable; adb shell svc data disable; sleep 6
stalled "no progress while offline" 10
adb shell svc wifi enable; adb shell svc data enable; sleep 10
grew "carries on when the connection returns" 50

log "== 6. Pause and Resume from the notification buttons"
adb shell am broadcast -n $PKG/com.railhistory.app.MapDownloadReceiver -a pause >/dev/null 2>&1; sleep 5
stalled "paused from the notification" 10
adb shell am broadcast -n $PKG/com.railhistory.app.MapDownloadReceiver -a resume >/dev/null 2>&1; sleep 5
grew "resumed from the notification" 30

log "== 7. force-stop (Android blocks all background work until the app is opened again)"
adb shell am force-stop $PKG; sleep 8
stalled "nothing runs right after force-stop (expected)" 8
adb shell am start -W -n $PKG/com.railhistory.app.PlacesActivity >/dev/null; sleep 6
adb exec-out screencap -p > "$OUT/mapdl-3-places-banner.png"
grew "resumes when the app is opened again" 40

log "== 8. cancel"
adb shell am broadcast -n $PKG/com.railhistory.app.MapDownloadReceiver -a cancel >/dev/null 2>&1; sleep 6
stalled "cancelled" 10
log "partial files left: $(adb shell ls $MAPS 2>/dev/null | grep -c '\.part')"

adb logcat -d -s RHMapDl:V RHMap:V WM-WorkerWrapper:I WM-SystemFgDispatcher:I > "$OUT/mapdl-log.txt" 2>&1
log "== warnings"; grep -E " W (RHMap|RHMapDl)" "$OUT/mapdl-log.txt" | head -20 | tee -a "$R"
log "== log tail"; tail -25 "$OUT/mapdl-log.txt" | tee -a "$R"
adb shell svc wifi disable || true; adb shell svc data disable || true
exit 0
