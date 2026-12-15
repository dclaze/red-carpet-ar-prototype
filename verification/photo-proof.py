"""Exercise actual production capture on a synthetic surface; this is not a real AR photo."""
import subprocess,time,pathlib
out=pathlib.Path('photo-evidence');out.mkdir(exist_ok=True)
def adb(*args): return subprocess.check_output(['adb',*args],text=True)
adb('install','-r','/tmp/RedCarpetUI.apk')
adb('logcat','-c')
adb('shell','am','start','-n','com.redcarpet.ar/com.google.ar.core.examples.java.helloar.PhotoProofActivity')
log=''
for _ in range(30):
    time.sleep(1)
    log=adb('logcat','-d','-s','PhotoProof:I','*:S')
    if 'capture_success' in log or 'capture_failure' in log: break
(out/'photo-proof.log').write_text(log)
print(log)
assert 'inactive_capture_rejected' in log, 'inactive capture not rejected'
assert 'capture_success' in log and 'jpeg=true' in log and 'overlay_excluded=true' in log, 'photo proof failed'
