"""Drive a simulated ARCore camera and capture observations; no real-world claim."""
import os, subprocess, sys, time
sys.path.insert(0, '/tmp')
import grpc
import emulator_controller_pb2 as pb
import emulator_controller_pb2_grpc as rpc

def adb(*args):
    return subprocess.run(['adb', *args], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def shot(name):
    with open('evidence/'+name+'.png','wb') as f: f.write(adb('exec-out','screencap','-p').stdout)

def move(stub, x=0, y=0, z=0, seconds=1):
    stub.setVirtualSceneCameraVelocity(pb.Velocity(x=x,y=y,z=z), timeout=5)
    time.sleep(seconds)
    stub.setVirtualSceneCameraVelocity(pb.Velocity(), timeout=5)

try:
    time.sleep(12)
    channel=grpc.insecure_channel('127.0.0.1:8554')
    grpc.channel_ready_future(channel).result(timeout=20)
    stub=rpc.EmulatorControllerStub(channel)
    stub.rotateVirtualSceneCamera(pb.RotationRadian(x=-0.50), timeout=5)
    time.sleep(2)
    for i in range(4):
        move(stub, x=0.15 if i%2==0 else -0.15, z=-0.12, seconds=1)
        time.sleep(1)
    shot('01-before-placement')
    dimensions=adb('shell','wm','size').stdout.decode().strip().split()[-1]
    width,height=(int(n) for n in dimensions.split('x'))
    for i, fraction in enumerate((.64,.72,.55)):
        adb('shell','input','tap',str(width//2),str(int(height*fraction)))
        time.sleep(3)
        shot('02-tap-'+str(i))
    move(stub,z=-.5,seconds=2)
    time.sleep(2)
    shot('03-after-walk')
    adb('shell','uiautomator','dump','/sdcard/ar-window.xml')
    with open('evidence/window.xml','wb') as f: f.write(adb('shell','cat','/sdcard/ar-window.xml').stdout)
    print('Captured simulated camera, floor taps, and movement. Inspect screenshots and logcat.')
except Exception as exc:
    print('Simulation failed:',repr(exc),file=sys.stderr)
    try: shot('failure')
    except Exception: pass
    sys.exit(1)
