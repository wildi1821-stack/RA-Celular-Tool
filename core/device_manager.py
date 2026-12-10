import argparse,json
from pathlib import Path
from . import detector,android_detector,mtp_detector,processor_detector,driver_manager
from . import platform_tools as platform_tools_mod
from platforms.mediatek import advanced, diagnostics
from platforms.qualcomm import diagnostics as qcom
from platforms.unisoc import diagnostics as spd
from platforms.samsung import diagnostics as samsung
from platforms.rockchip import diagnostics as rk
from platforms.allwinner import diagnostics as aw
from platforms.amlogic import diagnostics as aml
def collect(platform_tools=None):
    adb,fastboot=platform_tools_mod.paths(platform_tools)
    report={'usb':[], 'usb_error':None,'portable':mtp_detector.scan(),'android':android_detector.scan(adb,fastboot)}
    try: report['usb']=list(detector.snapshot().values())
    except Exception as exc: report['usb_error']=str(exc)
    for d in report['android']['devices']: d['processor']=processor_detector.identify(d.get('info',{}))
    report['mediatek_usb'] = diagnostics.identify(report['usb'])
    for d in report['android']['devices']:
        d['mediatek'] = advanced.identify(d.get('info') or {})
    report['qualcomm_usb'] = qcom.identify_usb(report['usb'])
    for d in report['android']['devices']:
        d['qualcomm'] = qcom.identify_cpu(d.get('info') or {})
    report['unisoc_usb'] = spd.identify_usb(report['usb'])
    for d in report['android']['devices']:
        d['unisoc'] = spd.identify_cpu(d.get('info') or {})
    report['samsung_usb'] = samsung.identify_usb(report['usb'])
    for d in report['android']['devices']:
        d['samsung'] = samsung.identify_device(d.get('info') or {})
    report['rockchip_usb'] = rk.identify_usb(report['usb'])
    for d in report['android']['devices']:
        d['rockchip'] = rk.identify_cpu(d.get('info') or {})
    report['allwinner_usb'] = aw.identify_usb(report['usb'])
    for d in report['android']['devices']:
        d['allwinner'] = aw.identify_cpu(d.get('info') or {})
    report['amlogic_usb'] = aml.identify_usb(report['usb'])
    for d in report['android']['devices']:
        d['amlogic'] = aml.identify_cpu(d.get('info') or {})
    report['drivers'] = driver_manager.scan()
    return report
def main():
    p=argparse.ArgumentParser(); p.add_argument('--platform-tools',type=Path); a=p.parse_args()
    print(json.dumps(collect(a.platform_tools),indent=2))
if __name__=='__main__': main()
