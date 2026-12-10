"""Explicit, non-destructive reboot operations using Android platform-tools."""
from datetime import datetime, timezone
from .android_detector import run, parse_devices

ACTIONS = {'adb': {'normal': ['reboot'], 'recovery': ['reboot','recovery'], 'bootloader': ['reboot','bootloader']}, 'fastboot': {'normal': ['reboot'], 'bootloader': ['reboot-bootloader']}}

def reboot(transport, serial, mode, confirmed=False, tool=None, runner=run):
    if confirmed is not True: raise ValueError('Confirmación requerida')
    if transport not in ACTIONS or mode not in ACTIONS[transport]: raise ValueError('Operación no admitida')
    if not isinstance(serial,str) or not serial or serial.startswith('-') or any(c.isspace() for c in serial): raise ValueError('Serie inválida')
    tool = tool or transport
    out,_ = runner(tool, ['devices','-l'] if transport=='adb' else ['devices'])
    matches=[d for d in parse_devices(out,transport=='adb') if d['serial']==serial]
    if len(matches)!=1 or matches[0]['state'] != ('device' if transport=='adb' else 'fastboot'): raise RuntimeError('Dispositivo ausente o no autorizado')
    out,err=runner(tool,['-s',serial,*ACTIONS[transport][mode]])
    return {'timestamp':datetime.now(timezone.utc).isoformat(),'transport':transport,'serial':serial,'mode':mode,'status':'command_accepted','stdout':out,'stderr':err,'arrival_verified':False}
