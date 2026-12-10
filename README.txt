RA CELULAR TOOL - Etapa 1.3
Windows 10/11, Python 3.10+ y Windows PowerShell.
Desde la carpeta extraida ejecutar:
python -m core.detector
python -m core.detector --watch
Ctrl+C para detener.
Pruebas: python -m unittest discover -s tests
No requiere paquetes externos. Los VID/PID son indicios, no confirman CPU ni modo.
El sondeo cada 2 segundos puede perder conexiones breves. No se ha probado en Windows real.

ETAPA 1.4 - ADB y Fastboot (Python 3.9+)
Descargar Platform-Tools oficial: https://developer.android.com/tools/releases/platform-tools
Desde la carpeta RA-Celular ejecutar:
python -m core.android_detector --platform-tools C:\platform-tools
O agregar platform-tools al PATH y ejecutar python -m core.android_detector
Autorizar la depuracion USB en el telefono para leer propiedades ADB.
Fastboot solo consulta variables; los campos no disponibles quedan nulos.
Pruebas: python -m unittest discover -s tests -v
No incluye binarios de Google. Pruebas simuladas, no validadas en Windows real.

ETAPA 1.5 - Windows WPD y catalogo inicial SoC
python -m core.mtp_detector
python -m core.device_manager --platform-tools C:\platform-tools
El informe mantiene USB, WPD y Android separados: no presupone que sean el mismo equipo.
WPD puede representar MTP, PTP u otros dispositivos. No confirma acceso a archivos.
El catalogo de 17 identificadores es parcial y usa coincidencias exactas; no deduce CPU desde VID/PID.
Requiere Python 3.10+. Pruebas simuladas; Windows y equipos fisicos pendientes.

ETAPA 2.1 - MediaTek (diagnostico de solo lectura)
python -m platforms.mediatek.diagnostics --scan
python -m platforms.mediatek.diagnostics --scatter C:\firmware\scatter.txt
python -m platforms.mediatek.diagnostics --da C:\firmware\DA.bin
Opcional: --expected-sha256 HASH (64 caracteres hexadecimales, obtenido de fuente confiable).
Scatter: parser parcial de formato textual clasico UTF-8; no valida compatibilidad ni mapa completo.
DA: tamano y SHA-256 solamente, sin ejecutar, verificar firma ni determinar compatibilidad.
No incluye loaders ni firmware. Pruebas simuladas; sin validacion fisica Windows.

ETAPA 2.2 - Catalogo MTK ampliado e integracion
python -m core.device_manager --platform-tools C:\platform-tools
Catalogo preliminar agrupado por prefijo numerico, no por generacion cronologica ni nombre comercial. No validado contra una fuente oficial completa. El informe MTK conserva USB y propiedades Android separados. La funcion platforms.mediatek.advanced.firmware_report(text, info) compara codigos declarados y detecta nombres duplicados y tamanos cero; no certifica compatibilidad. No ejecuta loaders ni escribe firmware. No existe aun una matriz verificada por modelo/firmware/DA.

ETAPA 2.3 - Qualcomm diagnostico local
python -m platforms.qualcomm.diagnostics --firehose C:\firmware\programmer.elf
python -m platforms.qualcomm.diagnostics --rawprogram C:\firmware\rawprogram0.xml
python -m platforms.qualcomm.diagnostics --patch C:\firmware\patch0.xml
Opcional --expected-sha256 HASH con --firehose. Inventario XML parcial UTF-8, no ejecuta instrucciones. EDL es indicio USB, no confirmacion de acceso. Catalogo preliminar sin validacion oficial completa. No verifica firmas ni compatibilidad. Sin pruebas fisicas Windows.

ETAPA 2.4 - Unisoc diagnostico local
python -m platforms.unisoc.diagnostics pac C:\firmware\firmware.pac
python -m platforms.unisoc.diagnostics fdl1 C:\firmware\fdl1.bin
python -m platforms.unisoc.diagnostics fdl2 C:\firmware\fdl2.bin
Opcional --expected-sha256 HASH. Inventario de tamano y hash solamente; no interpreta estructura PAC, no extrae ni ejecuta FDL. Catalogo preliminar, sin validacion oficial completa. VID no confirma modo ni CPU. Sin pruebas fisicas Windows.

Etapa 2.5 Samsung: python -m platforms.samsung.diagnostics AP_archivo.tar.md5
Inventario TAR sin extraccion; SHA-256 y MD5 convencional si se reconoce el trailer.
No verifica firmas, compatibilidad ni modo Download real. Catalogo Exynos preliminar.

Etapa 2.6: Rockchip (solo lectura). Ejecutar python -m platforms.rockchip.diagnostics img archivo.img --expected-sha256 HASH. También acepta loader. La identificación MaskROM/Loader se basa únicamente en el nombre USB; no confirma el protocolo. El catálogo es preliminar y la inspección no valida el formato interno ni firmas.

Etapa 2.7: Allwinner. VID 1F3A, PID EFE8 como indicio FEL, no confirmacion. Catalogo preliminar; no identifica el chip por USB. Inspeccion local de IMG: python -m platforms.allwinner.diagnostics img archivo.img --expected-sha256 HASH (opcional). No interpreta formato ni valida firmas.

Etapa 2.8: Amlogic. VID 1B8E PID C003 como indicio USB Burning, no confirmacion. Catalogo preliminar. python -m platforms.amlogic.diagnostics img archivo.img --expected-sha256 HASH (opcional); acepta bin. Solo tamano y hash, sin validacion de formato, firma ni compatibilidad.

Etapa 3.1: inventario de drivers Windows. python -m core.driver_manager
Plan de instalacion manual: python -m core.driver_manager --plan-inf C:\drivers\oem.inf
Solo inventario de dispositivos presentes USB/COM/WPD; estado de firma informado por Windows, no verificacion criptografica independiente. El plan no instala ni descarga drivers. Obtener paquetes oficiales del fabricante o Windows Update. No desactivar firmas. Sin pruebas fisicas Windows.

Etapa 3.2: instalar con python -m pip install -r requirements.txt y ejecutar python main.py. Interfaz de diagnóstico; escaneo manual, no monitor continuo. No instala drivers.

Etapa 4.1: botón Analizar firmware. Clasificación por nombre, SHA-256 y comparación textual de modelos. No valida firmas ni permite flasheo.

Etapa 4.2: botón Reinicio Android. Seleccione transporte, serie exacta y modo; confirme. Requiere Platform-Tools oficiales y dispositivo autorizado. No borra datos. El éxito del comando no confirma el modo de llegada.

Etapa 4.3: core.flash_plan.plan genera un informe preliminar de flasheo sin escritura.
Comprueba selección, estado, modelo observado, hash y confirmación. Siempre bloquea
la escritura porque no existe validación independiente de firma y compatibilidad.
Disponible como API Python; todavía no integrado en la interfaz gráfica.

Etapa 4.4: Copias de seguridad ADB de carpetas compartidas autorizadas. Python 3.11+. Los respaldos no se cifran; usar destino privado. Restauración al mismo número de serie en nueva carpeta Download. No se verifica hash remoto.

Etapa 4.5: activar Monitor USB y seleccionar su panel. Sondeo PnP cada 2 segundos cuando no hay consulta activa. Conserva hasta 500 eventos en memoria; exportar JSON para guardar. Cambios de InstanceId aparecen como desconexión/conexión; no se correlacionan dispositivos físicos.

Etapa 4.6: botón Modelos, catálogo SQLite local (LOCALAPPDATA/RA-Celular/models.sqlite3). 23 referencias iniciales no verificadas; CPU vacío significa desconocido. Actualización programática mediante Catalog.upsert; no autoriza flasheo. No incluye actualización remota.

ETAPA 4.7 - Compilacion Windows
Instalar Python 3.12 x64 desde python.org (incluyendo el launcher py).
Desde PowerShell, en la carpeta del proyecto: .\build_windows.ps1
El resultado esperado es dist\RA Celular\RA Celular.exe y RA-Celular-portable.zip.
Conservar toda la carpeta dist, no solamente el EXE. No requiere Python en el PC destino.
Platform-Tools oficiales se descargan aparte desde https://developer.android.com/tools/releases/platform-tools y se seleccionan en la interfaz.
Para instalador opcional, abrir installer.iss con Inno Setup 6 y compilar despues de generar dist.
SQLite se guarda en LOCALAPPDATA\RA-Celular, no en el directorio de instalacion.
La compilacion y el instalador no se han probado en Windows. No estan firmados.
