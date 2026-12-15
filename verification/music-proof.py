"""Test-only launcher exercises the byte-identical production music service, not AR placement."""
import subprocess, time, re, pathlib
out = pathlib.Path('music-evidence'); out.mkdir(exist_ok=True)
def adb(*args): return subprocess.check_output(['adb', *args], text=True)
adb('install', '-r', '/tmp/MusicProof.apk')
def action(name, track=None, volume=None):
    command=['shell','am','start','-n','com.redcarpet.ar/com.google.ar.core.examples.java.helloar.MusicProofActivity','-a','com.redcarpet.test.'+name+str(time.monotonic_ns()),'--es','action','com.redcarpet.ar.'+name]
    if track is not None: command += ['--ei','track',str(track)]
    if volume is not None: command += ['--ef','volume',str(volume)]
    adb(*command); time.sleep(2)
def state(label, title, expected):
    raw=adb('shell','dumpsys','media_session'); (out/(label+'.txt')).write_text(raw)
    assert 'com.redcarpet.ar/Red Carpet Music' in raw, label+' missing session'
    block=raw.split('Red Carpet Music com.redcarpet.ar/Red Carpet Music',1)[1].split('queueTitle',1)[0]
    m=re.search(r'state=PlaybackState \{state=(\d+), position=(\d+).*?updated=(\d+)',block)
    assert m and int(m.group(1))==expected and title in block, label+' unexpected: '+block
    return int(m.group(3))
action('SET_VOLUME',volume=.37)
prefs=adb('shell','run-as','com.redcarpet.ar','cat','shared_prefs/runway_music.xml')
assert 'name=\"volume\" value=\"0.37\"' in prefs, prefs
assert 'com.redcarpet.ar/Red Carpet Music' not in adb('shell','dumpsys','media_session'), 'Volume alone unexpectedly started music'
action('ENSURE_PLAYING'); state('automatic-spotlight','Spotlight',3)
action('PLAY',1); updated=state('afterparty-selected','Afterparty',3)
action('SET_VOLUME',volume=.8)
assert state('volume-while-playing','Afterparty',3)==updated
prefs=adb('shell','run-as','com.redcarpet.ar','cat','shared_prefs/runway_music.xml')
assert 'name=\"volume\" value=\"0.8\"' in prefs, prefs
time.sleep(3)
action('ENSURE_PLAYING'); after=state('already-playing','Afterparty',3)
assert after == updated, 'ENSURE restarted or changed an already-playing track'
action('TOGGLE'); state('paused','Afterparty',2)
action('ENSURE_PLAYING'); state('resumed','Afterparty',3)
action('STOP'); action('ENSURE_PLAYING'); state('restored-selection','Afterparty',3)
print('PASS: automatic start, preserve playing track, resume paused track, persist selection after stop')
