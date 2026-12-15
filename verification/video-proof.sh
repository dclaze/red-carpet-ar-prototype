#!/bin/bash
set -eu
mkdir -p video-evidence
adb install -r /tmp/app-debug.apk
adb shell pm grant com.redcarpet.ar android.permission.RECORD_AUDIO
adb logcat -c
adb shell am start -n com.redcarpet.ar/com.google.ar.core.examples.java.helloar.VideoProofActivity
for count in $(seq 1 40); do
  adb logcat -d -s VideoProof:* > video-evidence/log.txt
  if grep -q 'SUCCESS' video-evidence/log.txt; then cat video-evidence/log.txt; exit 0; fi
  if grep -q 'FAIL' video-evidence/log.txt; then cat video-evidence/log.txt; exit 1; fi
  sleep 1
done
adb logcat -d > video-evidence/all-logs.txt
cat video-evidence/log.txt
exit 1
