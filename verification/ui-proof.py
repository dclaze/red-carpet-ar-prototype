"""Capture the production layout and activity logic in a test-only no-AR fixture."""
import subprocess, time, pathlib
out=pathlib.Path('ui-evidence');out.mkdir(exist_ok=True)
def adb(*args): return subprocess.run(['adb',*args],check=True,stdout=subprocess.PIPE).stdout
adb('install','-r','/tmp/RedCarpetUI.apk')
adb('shell','wm','size','320x700')
adb('shell','wm','density','160')
for name,scale in [('normal','1.0'),('large','2.0')]:
    adb('shell','settings','put','system','font_scale',scale)
    adb('shell','am','force-stop','com.redcarpet.ar')
    adb('shell','am','start','-n','com.redcarpet.ar/com.google.ar.core.examples.java.helloar.HelloArActivity','--ez','simulate_no_ar','true')
    time.sleep(5)
    (out/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    adb('shell','uiautomator','dump','/sdcard/view.xml')
    raw=adb('shell','cat','/sdcard/view.xml')
    (out/(name+'.xml')).write_bytes(raw)
    assert b'com.redcarpet.ar:id/runway_action' in raw, name+' missing placement control'
    assert b'com.redcarpet.ar:id/forever_button' in raw, name+' missing mode controls'
print('Captured UI fixtures at normal and 200% text; inspect screenshots and controls manually.')
