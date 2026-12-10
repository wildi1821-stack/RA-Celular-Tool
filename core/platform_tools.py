"""Localiza adb/fastboot sin depender de instalacion externa.

Prioridad de busqueda, de mayor a menor:
1. Carpeta elegida por el tecnico en la interfaz (se respeta siempre).
2. Copia empaquetada en 'platform-tools' junto al ejecutable (PyInstaller) o
   en la raiz del proyecto (ejecucion desde codigo).
3. Nombre pelado en el PATH del sistema.

Solo resuelve rutas de herramientas oficiales de solo lectura; no ejecuta nada.
"""
import sys
from pathlib import Path


def _base_dir():
    """Carpeta donde viven los datos empaquetados.

    PyInstaller define sys._MEIPASS tanto en modo one-file como one-folder;
    fuera del empaquetado usamos la raiz del proyecto (padre de core/).
    """
    base = getattr(sys, "_MEIPASS", None)
    return Path(base) if base else Path(__file__).resolve().parent.parent


def bundled_dir():
    """Ruta de la carpeta 'platform-tools' empaquetada, o None si no existe."""
    candidate = _base_dir() / "platform-tools"
    return candidate if candidate.is_dir() else None


def _exe(name):
    return name + ".exe" if sys.platform == "win32" else name


def resolve(name, selected=None):
    """Devuelve la ruta (str) de 'adb' o 'fastboot' segun la prioridad.

    name: 'adb' o 'fastboot'.
    selected: carpeta elegida por el tecnico (Path/str) o None.
    Si no encuentra un archivo real, devuelve el nombre pelado para el PATH.
    """
    exe = _exe(name)
    if selected:
        candidate = Path(selected) / exe
        if candidate.is_file():
            return str(candidate)
    bundle = bundled_dir()
    if bundle:
        candidate = bundle / exe
        if candidate.is_file():
            return str(candidate)
    return name


def paths(selected=None):
    """Par (adb, fastboot) ya resuelto, para alimentar scan()/collect()."""
    return resolve("adb", selected), resolve("fastboot", selected)
