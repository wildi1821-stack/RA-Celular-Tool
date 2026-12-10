"""Read-only Android diagnostics using official platform-tools."""
import argparse
import json
import subprocess
from pathlib import Path

PROPS = {'brand':'ro.product.brand','manufacturer':'ro.product.manufacturer','model':'ro.product.model','soc':'ro.soc.model','soc_manufacturer':'ro.soc.manufacturer','platform':'ro.board.platform','android':'ro.build.version.release','security_patch':'ro.build.version.security_patch','bootloader':'ro.bootloader','verified_boot':'ro.boot.verifiedbootstate','flash_locked':'ro.boot.flash.locked','slot_suffix':'ro.boot.slot_suffix','build_fingerprint':'ro.build.fingerprint','build_id':'ro.build.id'}
VARS = ('product','serialno','version-bootloader','unlocked','secure','is-userspace','current-slot','slot-count')

def run(tool, args):
    result = subprocess.run([str(tool), *args], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=15, check=False)
    if result.returncode:
        raise RuntimeError(f'{Path(tool).name}: {result.stderr.strip() or result.stdout.strip()}')
    return result.stdout, result.stderr

def parse_devices(output, adb=True):
    devices=[]
    for line in output.splitlines():
        parts=line.split()
        if len(parts)<2 or line.startswith(('List of devices','*')): continue
        devices.append({'serial':parts[0], 'state':parts[1], 'transport':'adb' if adb else 'fastboot'})
    return devices

def parse_var(output, name):
    for line in output.splitlines():
        line=line.strip().removeprefix('(bootloader)').strip()
        if line.startswith(name+':'):
            return line.split(':',1)[1].strip() or None
    return None

def scan(adb='adb', fastboot='fastboot', runner=run):
    report={'devices':[], 'errors':[]}
    for tool, is_adb in ((adb,True),(fastboot,False)):
        try:
            out,_=runner(tool,['devices','-l'] if is_adb else ['devices'])
            devices=parse_devices(out,is_adb)
        except (OSError,RuntimeError,subprocess.SubprocessError) as exc:
            report['errors'].append({'tool':str(tool),'error':str(exc)}); continue
        for device in devices:
            report['devices'].append(device)
            device['info']={}; device['errors']=[]
            if is_adb and device['state']!='device': continue
            if not is_adb and device['state']!='fastboot': continue
            for key, prop in (PROPS.items() if is_adb else ((v,v) for v in VARS)):
                try:
                    args=['-s',device['serial'],'shell','getprop',prop] if is_adb else ['-s',device['serial'],'getvar',prop]
                    out,err=runner(tool,args)
                    device['info'][key]=(out.strip() or None) if is_adb else parse_var(out+'\n'+err,prop)
                except (OSError,RuntimeError,subprocess.SubprocessError) as exc:
                    device['info'][key]=None; device['errors'].append({'field':key,'error':str(exc)})
    return report

def main():
    p=argparse.ArgumentParser(); p.add_argument('--platform-tools',type=Path); args=p.parse_args()
    paths=[args.platform_tools/(name+'.exe') if args.platform_tools else name for name in ('adb','fastboot')]
    print(json.dumps(scan(*paths),ensure_ascii=True,indent=2))

if __name__=='__main__': main()
