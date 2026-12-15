#!/usr/bin/env bash
set -u
mkdir -p evidence
adb shell wm density 160
adb install -r /tmp/arcore.apk > evidence/arcore-install.txt 2>&1 || { cat evidence/arcore-install.txt; exit 1; }
adb install -r /tmp/RedCarpet.apk > evidence/app-install.txt 2>&1 || { cat evidence/app-install.txt; exit 1; }
adb shell pm grant com.redcarpet.ar android.permission.CAMERA
adb shell pm grant com.redcarpet.ar android.permission.POST_NOTIFICATIONS 2>/dev/null || true
adb logcat -c
adb shell am start -n com.redcarpet.ar/com.google.ar.core.examples.java.helloar.HelloArActivity
python verification/virtual-scene-check.py
result=$?
python verification/control-scene.py || true
adb logcat -d -v threadtime > evidence/logcat.txt
adb shell dumpsys activity activities > evidence/activities.txt
exit "$result"
