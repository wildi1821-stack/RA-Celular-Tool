"""Local workflow for carrier-authorized network unlock requests.

No command is executed on the phone. ADB reports identity only; all operator
decisions and SIM test results are explicitly technician-reported.
"""
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

STATES = {
    "prepared": "Solicitud preparada",
    "submitted": "Solicitud enviada al operador",
    "approved": "Aprobación comunicada por el operador",
    "rejected": "Solicitud rechazada por el operador",
    "test_passed": "Prueba con otra SIM superada (declarada)",
    "test_failed": "Prueba con otra SIM fallida (declarada)",
    "test_inconclusive": "Prueba no concluyente (declarada)",
}
NEXT = {
    "prepared": ("submitted",),
    "submitted": ("approved", "rejected"),
    "approved": ("test_passed", "test_failed", "test_inconclusive"),
    "test_failed": ("test_passed", "test_inconclusive"),
    "test_inconclusive": ("test_passed", "test_failed"),
    "test_passed": (),
    "rejected": (),
}

def now():
    return datetime.now(timezone.utc).isoformat()

def pixel_devices(report):
    """Return only authorized ADB Pixel identities, without serial or IMEI."""
    result = []
    for device in report.get("android", {}).get("devices", []):
        if device.get("transport") != "adb" or device.get("state") != "device":
            continue
        info = device.get("info") or {}
        maker = (info.get("manufacturer") or "").strip()
        model = (info.get("model") or "").strip()
        if maker.casefold() == "google" and model.casefold().startswith("pixel "):
            result.append({"model": model, "android": (info.get("android") or "Desconocido").strip(),
                           "lock_status": "indeterminado"})
    return result

def history_path():
    root = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share")
    return root / "RA-Celular" / "network_unlock_cases.json"

def read_cases(path):
    path = Path(path)
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or any(not isinstance(row, dict) or
            row.get("state") not in STATES or not isinstance(row.get("events"), list)
            or not all(isinstance(row.get(k), str) for k in ("id", "model", "android", "carrier"))
            for row in data):
        raise ValueError("Historial inválido; no se sobrescribirá.")
    return data

def write_cases(path, cases):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".network-unlock-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(cases, stream, ensure_ascii=False, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def create_case(path, identity, carrier, consent=False):
    if consent is not True:
        raise ValueError("Confirma la autorización del titular.")
    model = str(identity.get("model") or "").strip()
    carrier = carrier.strip()
    if not model.casefold().startswith("pixel ") or not carrier or len(carrier) > 100:
        raise ValueError("Selecciona un Pixel e identifica su operador original.")
    cases = read_cases(path)
    case = {"id": uuid4().hex[:12], "model": model,
            "android": str(identity.get("android") or "Desconocido"),
            "carrier": carrier, "state": "prepared",
            "lock_status": "indeterminado", "owner_authorization_reported": True,
            "events": [{"state": "prepared", "time": now(), "source": "technician_reported"}]}
    cases.append(case)
    write_cases(path, cases)
    return case

def advance_case(path, case_id, state):
    cases = read_cases(path)
    matches = [case for case in cases if case["id"] == case_id]
    if len(matches) != 1:
        raise ValueError("Caso inexistente o duplicado.")
    case = matches[0]
    if state not in NEXT[case["state"]]:
        raise ValueError("Transición no permitida.")
    case["state"] = state
    case["events"].append({"state": state, "time": now(), "source": "technician_reported"})
    write_cases(path, cases)
    return case
