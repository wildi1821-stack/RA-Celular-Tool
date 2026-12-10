"""Fail-closed firmware preflight; no device writes or executable commands."""
from core.firmware_manager import inspect


def plan(path, expected_sha256, serial, device_model, firmware_model, devices, confirmed=False):
    report = inspect(path, expected_sha256, device_model, firmware_model)
    matches = [d for d in devices if d.get('serial') == serial and serial]
    reasons = []
    if len(matches) != 1:
        reasons.append('Selección de dispositivo ausente o ambigua.')
    else:
        d = matches[0]
        if (d.get('transport'), d.get('state')) not in {('adb','device'),('fastboot','fastboot')}:
            reasons.append('Estado de conexión no admitido.')
        observed = d.get('info', {}).get('model')
        if not observed or observed.strip().casefold() != device_model.strip().casefold():
            reasons.append('Modelo observado no confirmado.')
    if not report['size']: reasons.append('Firmware vacío.')
    if report['hash_matches'] is not True: reasons.append('SHA-256 no coincide o falta referencia.')
    if report['model_matches'] is not True: reasons.append('Modelos no coincidentes.')
    if report['kind'] == 'desconocido': reasons.append('Formato desconocido.')
    if confirmed is not True: reasons.append('Confirmación del operador pendiente.')
    preliminary_ok = not reasons
    reasons.append('Firma oficial y compatibilidad de hardware no verificadas; escritura bloqueada.')
    return {'serial': serial, 'firmware': report, 'preliminary_ok': preliminary_ok,
            'write_allowed': False, 'status': 'blocked', 'reasons': reasons}
