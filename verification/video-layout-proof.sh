#!/bin/bash
set -eu
mkdir -p video-evidence
adb install -r /tmp/app-debug.apk
adb shell wm size 320x720
adb shell wm density 160
for size in 1.0 2.0; do
  adb shell settings put system font_scale "$size"
  adb shell am force-stop com.redcarpet.ar
  adb shell am start -n com.redcarpet.ar/com.google.ar.core.examples.java.helloar.VideoLayoutProofActivity
  sleep 3
  adb exec-out screencap -p > "video-evidence/layout-$size.png"
  adb shell uiautomator dump /sdcard/window.xml >/dev/null
  adb pull /sdcard/window.xml "video-evidence/layout-$size.xml" >/dev/null
  python3 - "$size" <<'PY'
import sys,xml.etree.ElementTree as ET,re
size=sys.argv[1]; root=ET.parse(f'video-evidence/layout-{size}.xml').getroot()
for name in ('Record video','Share'):
 nodes=[n for n in root.iter('node') if n.get('text')==name]
 assert nodes, f'{name} absent at {size}'
 n=nodes[0]; bounds=[int(x) for x in re.findall(r'\d+',n.get('bounds'))]
 assert n.get('enabled')=='true' and bounds[2]>bounds[0] and bounds[3]-bounds[1]>=44 and bounds[3]<=720, (name,bounds)
print('controls visible at font scale',size)
PY
done
