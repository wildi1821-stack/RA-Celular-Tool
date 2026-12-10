"""Windows driver inventory; no automatic installation or security changes."""
import argparse
import json
import re
import subprocess
from pathlib import Path

COMMAND = r'''[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; $ErrorActionPreference='Stop'; $signed=@{}; Get-CimInstance Win32_PnPSignedDriver | ForEach-Object { if ($_.DeviceID) { $signed[$_.DeviceID]=$_ } }; @(Get-CimInstance Win32_PnPEntity | Where-Object { $_.Present -eq $true -and ($_.PNPDeviceID -match '^(USB|USBSTOR|SWD\\WPDBUSENUM)\\' -or $_.PNPClass -eq 'Ports') } | ForEach-Object { $d=$signed[$_.PNPDeviceID]; [pscustomobject]@{id=$_.PNPDeviceID; name=$_.Name; code=$_.ConfigManagerErrorCode; provider=$d.DriverProviderName; version=$d.DriverVersion; inf=$d.InfName; signed=$d.IsSigned} }) | ConvertTo-Json -Depth 3 -Compress'''
VENDORS={'0E8D':'MediaTek','05C6':'Qualcomm','1782':'Unisoc','04E8':'Samsung','2207':'Rockchip','1F3A':'Allwinner','1B8E':'Amlogic','18D1':'Google/Android'}
ERRORS={0:'ok',10:'cannot_start',22:'disabled',28:'driver_missing',31:'cannot_load',43:'device_reported_error',52:'signature_error'}

def parse(output):
    rows=json.loads(output.strip() or '[]') or []
    if isinstance(rows,dict): rows=[rows]
    result=[]
    for row in rows:
        if not isinstance(row,dict) or not row.get('id'): continue
        match=re.search(r'VID_([0-9A-F]{4})',row['id'],re.I)
        vid=match.group(1).upper() if match else None
        code=row.get('code')
        result.append({**row,'vid':vid,'vendor_hint':VENDORS.get(vid,'Unknown'),'diagnosis':ERRORS.get(code,'unknown' if code is None else 'other_error'),'signature_status':'reported_signed' if row.get('signed') is True else 'reported_unsigned' if row.get('signed') is False else 'unknown'})
    return result

def scan():
    try:
        r=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',COMMAND],capture_output=True,encoding='utf-8',errors='replace',timeout=90,check=True)
        return {'devices':parse(r.stdout),'error':None}
    except (OSError,ValueError,subprocess.SubprocessError) as exc:
        return {'devices':[],'error':str(exc)}

def package_plan(path):
    p=Path(path).resolve(strict=True)
    if not p.is_file() or p.suffix.lower()!='.inf': raise ValueError('Select an existing INF file')
    return {'inf':str(p),'command':['pnputil.exe','/add-driver',str(p),'/install'],'executed':False,'instructions':'Obtain package from OEM or Windows Update; verify publisher and compatibility. Run command manually in elevated terminal only after review. Windows enforces driver signing. This plan does not verify the package signature.'}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--plan-inf'); a=p.parse_args()
    print(json.dumps(package_plan(a.plan_inf) if a.plan_inf else scan(),indent=2))
if __name__=='__main__': main()
