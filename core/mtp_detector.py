"""Enumerate Windows portable devices; WPD alone does not prove MTP."""
import json
import subprocess
COMMAND = "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; @(Get-PnpDevice -PresentOnly -Class WPD -ErrorAction Stop | Select-Object InstanceId,FriendlyName,Class,Status) | ConvertTo-Json -Compress"
def parse(output):
    data=json.loads(output.strip() or '[]') or []
    if isinstance(data,dict): data=[data]
    return [{'instance_id':x.get('InstanceId'),'name':x.get('FriendlyName'),'status':x.get('Status'),'transport_hint':'MTP possible' if 'mtp' in (x.get('FriendlyName') or '').lower() else 'WPD (MTP/PTP not confirmed)'} for x in data if x.get('InstanceId')]
def scan():
    try:
        r=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',COMMAND],capture_output=True,encoding='utf-8',errors='replace',timeout=40,check=True)
        return {'devices':parse(r.stdout),'error':None}
    except (OSError,ValueError,subprocess.SubprocessError) as exc:
        return {'devices':[],'error':str(exc)}
if __name__=='__main__': print(json.dumps(scan(),indent=2))
