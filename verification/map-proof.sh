#!/bin/bash
set -eu
mkdir -p video-evidence
trap 'adb logcat -d -t 500 > video-evidence/map-logcat.txt || true' EXIT
adb install -r /tmp/RedCarpet-map-proof.apk
adb shell am start -n com.redcarpet.ar/com.google.ar.core.examples.java.helloar.RoomMapProofActivity
sleep 4
adb exec-out screencap -p > video-evidence/map-synthetic.png
adb shell uiautomator dump /sdcard/map.xml >/dev/null
adb pull /sdcard/map.xml video-evidence/map.xml >/dev/null
grep -q 'Your room' video-evidence/map.xml
grep -q 'Shared rooms are not connected yet' video-evidence/map.xml
