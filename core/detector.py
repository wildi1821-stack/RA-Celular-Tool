import argparse
import json
import re
import subprocess
import time

VENDORS = {'1B8E':'Amlogic','0E8D':'MediaTek','05C6':'Qualcomm','1782':'Unisoc/Spreadtrum','04E8':'Samsung','2207':'Rockchip','1F3A':'Allwinner'}
MODES = {('1B8E','C003'):'Posible USB Burning',('1F3A','EFE8'):'Posible FEL',('0E8D','0003'):'Posible BROM',('0E8D','2000'):'Posible Preloader',('05C6','9008'):'Posible EDL 9008'}

def classify(instance_id):
    match = re.search(r'VID_([0-9A-F]{4})&PID_([0-9A-F]{4})', instance_id.upper())
    if not match:
        return None
    vid,pid = match.groups()
    return {'vid':vid,'pid':pid,'vendor_hint':VENDORS.get(vid,'Desconocido'),'mode_hint':MODES.get((vid,pid),'No confirmado')}

def snapshot():
    command = "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; @(Get-PnpDevice -PresentOnly -ErrorAction Stop | Select-Object InstanceId,FriendlyName,Class,Status) | ConvertTo-Json -Compress"
    result = subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',command],capture_output=True,encoding='utf-8',errors='replace',timeout=40,check=True)
    data = json.loads(result.stdout or '[]') or []
    if isinstance(data,dict): data=[data]
    devices = {}
    for item in data:
        ident=item.get('InstanceId') or ''
        name=item.get('FriendlyName') or ''
        info=classify(ident)
        port=re.search(r'\bCOM\d+\b',name,re.I)
        if info or port:
            devices[ident]={'instance_id':ident,'name':name,'class':item.get('Class'),'status':item.get('Status'),'port':port.group().upper() if port else None,**(info or {})}
    return devices

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--watch',action='store_true')
    args=parser.parse_args()
    previous={}
    try:
        while True:
            current=snapshot()
            if not args.watch:
                print(json.dumps(list(current.values()),ensure_ascii=False,indent=2)); return
            for key in current.keys()-previous.keys(): print(json.dumps({'event':'connected','device':current[key]},ensure_ascii=False),flush=True)
            for key in previous.keys()-current.keys(): print(json.dumps({'event':'disconnected','device':previous[key]},ensure_ascii=False),flush=True)
            previous=current
            time.sleep(2)
    except KeyboardInterrupt: return
    except (OSError,subprocess.SubprocessError,ValueError) as exc:
        parser.exit(1,f'Error de deteccion: {exc}\n')

if __name__=='__main__': main()
