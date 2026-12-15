"""Control: run Google's hello_ar_java on the same emulator after the candidate."""
import subprocess,sys,time
sys.path.insert(0,'/tmp')
import grpc
import emulator_controller_pb2 as pb
import emulator_controller_pb2_grpc as rpc

def adb(*args):return subprocess.run(['adb',*args],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def shot(name):open('evidence/'+name+'.png','wb').write(adb('exec-out','screencap','-p').stdout)
try:
 adb('install','-r','/tmp/Google-ARCore-Control.apk')
 adb('shell','pm','grant','com.redcarpet.ar.control','android.permission.CAMERA')
 adb('shell','am','force-stop','com.redcarpet.ar')
 adb('shell','am','start','-n','com.redcarpet.ar.control/com.google.ar.core.examples.java.helloar.HelloArActivity')
 time.sleep(12)
 stub=rpc.EmulatorControllerStub(grpc.insecure_channel('127.0.0.1:8554'))
 for i in range(6):
  stub.setVirtualSceneCameraVelocity(pb.Velocity(x=.15 if i%2==0 else -.15,z=-.08),timeout=5)
  time.sleep(1.5)
  stub.setVirtualSceneCameraVelocity(pb.Velocity(),timeout=5);time.sleep(.5)
 shot('04-google-control')
 adb('shell','uiautomator','dump','/sdcard/control-window.xml')
 open('evidence/control-window.xml','wb').write(adb('shell','cat','/sdcard/control-window.xml').stdout)
 open('evidence/control-logcat.txt','wb').write(adb('logcat','-d','-v','threadtime').stdout)
 print('Google control scene captured; inspect control UI and VIO logs.')
except Exception as exc:
 print('Google control run failed:',repr(exc),file=sys.stderr)
 try:shot('control-failure')
 except Exception:pass
 sys.exit(1)
