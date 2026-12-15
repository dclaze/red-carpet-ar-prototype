"""Drive ARCore in a virtual camera scene; screenshots are not real-world evidence."""
import sys, subprocess, time, re, xml.etree.ElementTree as ET
from PIL import Image
sys.path.insert(0, '/tmp')
import grpc
import emulator_controller_pb2 as pb
import emulator_controller_pb2_grpc as rpc

def adb(*args): return subprocess.run(['adb', *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
def shot(name):
    with open('evidence/'+name+'.png','wb') as f: f.write(adb('exec-out','screencap','-p').stdout)
def xml():
    adb('shell','uiautomator','dump','/sdcard/ar-window.xml')
    raw=adb('shell','cat','/sdcard/ar-window.xml').stdout
    return ET.fromstring(raw), raw

def click_node(root, **props):
    for node in root.iter('node'):
        if all(node.get(k)==v for k,v in props.items()):
            x1,y1,x2,y2=map(int,re.findall(r'\d+',node.get('bounds')))
            adb('shell','input','tap',str((x1+x2)//2),str((y1+y2)//2)); return True
    return False

def move(stub, x=0, y=0, z=0, seconds=1):
    stub.setVirtualSceneCameraVelocity(pb.Velocity(x=x,y=y,z=z), timeout=5)
    time.sleep(seconds)
    stub.setVirtualSceneCameraVelocity(pb.Velocity(), timeout=5)

def red_fraction(path):
    im=Image.open(path).convert('RGB');w,h=im.size
    count=total=0
    for y in range(int(h*.2),int(h*.85),8):
        for x in range(int(w*.1),int(w*.9),8):
            r,g,b=im.getpixel((x,y));total+=1
            if r>50 and r-g>45 and r-b>35:count+=1
    return count/total

try:
    time.sleep(12)
    music_error=None
    try:
        root,_=xml()
        if not click_node(root, **{'resource-id':'com.redcarpet.ar:id/music_button'}): raise RuntimeError('Music button missing')
        time.sleep(1);root,_=xml()
        if not click_node(root, **{'text':'Spotlight'}): raise RuntimeError('Original Spotlight track missing')
        time.sleep(3);shot('00-music-playing')
        before=adb('shell','dumpsys','media_session').stdout.decode()
        open('evidence/music-started.txt','w').write(before)
        if 'Red Carpet Music' not in before or 'Spotlight' not in before or not re.search(r'state=(?:PLAYING\()?3',before):
            raise RuntimeError('Original track did not enter playing state')
        adb('shell','input','keyevent','KEYCODE_POWER');time.sleep(3)
        locked=adb('shell','dumpsys','media_session').stdout.decode()
        power=adb('shell','dumpsys','power').stdout.decode()
        open('evidence/music-locked.txt','w').write(locked)
        if 'mWakefulness=Asleep' not in power or 'Red Carpet Music' not in locked or not re.search(r'state=(?:PLAYING\()?3',locked):
            raise RuntimeError('Music did not remain playing with screen off')
        adb('shell','input','keyevent','KEYCODE_WAKEUP');adb('shell','wm','dismiss-keyguard');time.sleep(2)
    except Exception as exc:
        music_error=repr(exc)
        print('Music verification failed:',music_error,file=sys.stderr)
        try: shot('music-failure')
        except Exception: pass
    adb('shell','am','start','-n','com.redcarpet.ar/com.google.ar.core.examples.java.helloar.HelloArActivity')
    time.sleep(10)
    channel=grpc.insecure_channel('127.0.0.1:8554');grpc.channel_ready_future(channel).result(timeout=20)
    stub=rpc.EmulatorControllerStub(channel)
    stub.rotateVirtualSceneCamera(pb.RotationRadian(x=-0.50), timeout=5)
    time.sleep(2)
    for i in range(8):
        move(stub,x=0.16 if i%2==0 else -0.16,z=-0.06,seconds=1.5)
        time.sleep(.5)
    shot('01-before-placement')
    width,height=(int(n) for n in adb('shell','wm','size').stdout.decode().strip().split()[-1].split('x'))
    base=red_fraction('evidence/01-before-placement.png'); strongest=0
    for i,fraction in enumerate((.64,.72,.55,.78)):
        adb('shell','input','tap',str(width//2),str(int(height*fraction)))
        time.sleep(3); name='02-tap-'+str(i);shot(name)
        delta=red_fraction('evidence/'+name+'.png')-base;strongest=max(strongest,delta)
        if delta>.025:break
    move(stub,z=-.3,seconds=2);time.sleep(2);shot('03-after-walk')
    root,raw=xml();open('evidence/window.xml','wb').write(raw)
    print('Strongest red-area gain after floor tap:',round(strongest,4))
    if strongest<=.025 or music_error:raise RuntimeError('Placement or music check failed: red gain='+str(strongest)+', music='+str(music_error))
except Exception as exc:
    print('Verification failed:',repr(exc),file=sys.stderr)
    try: shot('failure')
    except Exception: pass
    sys.exit(1)
