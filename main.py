import json
from pathlib import Path
from PySide6.QtCore import QThread, Signal, QTimer
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QPushButton,QListWidget,QPlainTextEdit,QLabel,QProgressBar,QFileDialog)
from core.device_manager import collect
from platforms.google.compatibility import assess
from core.detector import snapshot
from core.monitor import Monitor
from core.model_catalog import Catalog
from core.driver_manager import package_plan
from core.firmware_manager import inspect
from core.firmware_catalog import inventory
from PySide6.QtWidgets import QInputDialog, QMessageBox, QDialog
from core.recovery import reboot, ACTIONS
from core.backup import backup, restore, FOLDERS
from datetime import datetime
from ui_network_unlock import open_network_unlock

class Scan(QThread):
    result=Signal(dict)
    failure=Signal(str)
    def __init__(self, tools):
        super().__init__(); self.tools=tools
    def run(self):
        try: self.result.emit(collect(self.tools))
        except Exception as exc: self.failure.emit(str(exc))

class MonitorScan(QThread):
    result=Signal(dict)
    failure=Signal(str)
    def run(self):
        try: self.result.emit(snapshot())
        except Exception as exc: self.failure.emit(str(exc))

class FirmwareScan(QThread):
    result=Signal(dict)
    failure=Signal(str)
    def __init__(self, args):
        super().__init__(); self.args=args
    def run(self):
        try: self.result.emit(inspect(*self.args))
        except Exception as exc: self.failure.emit(str(exc))

class CatalogWorker(FirmwareScan):
    def run(self):
        try: self.result.emit(inventory(*self.args))
        except Exception as exc: self.failure.emit(str(exc))

class RecoveryWorker(FirmwareScan):
    def run(self):
        try: self.result.emit(reboot(*self.args))
        except Exception as exc: self.failure.emit(str(exc))

class BackupWorker(FirmwareScan):
    def run(self):
        try: self.result.emit(self.args[0](*self.args[1:]))
        except Exception as exc: self.failure.emit(str(exc))

class Window(QMainWindow):
    sections={'Resumen':None,'USB / COM':'usb','ADB / Fastboot':'android','WPD / MTP':'portable','MediaTek':'mediatek_usb','Qualcomm':'qualcomm_usb','Unisoc':'unisoc_usb','Samsung':'samsung_usb','Rockchip':'rockchip_usb','Allwinner':'allwinner_usb','Amlogic':'amlogic_usb','Drivers':'drivers','Monitor USB':'monitor_usb'}
    def __init__(self):
        super().__init__(); self.setWindowTitle('RA CELULAR TOOL | 6.0 RC1'); self.resize(1050,720); self.report={}; self.tools=None; self.worker=None; self.firmware_worker=None; self.recovery_worker=None
        root=QWidget(); self.setCentralWidget(root); layout=QVBoxLayout(root)
        title=QLabel('RA CELULAR TOOL  /  Diagnóstico'); title.setStyleSheet('font-size:25px;font-weight:bold;color:#38bdf8'); layout.addWidget(title)
        bar=QHBoxLayout(); layout.addLayout(bar)
        self.scan=QPushButton('Detectar dispositivos'); self.scan.clicked.connect(self.start); bar.addWidget(self.scan)
        tools=QPushButton('Platform-Tools'); tools.clicked.connect(self.choose_tools); bar.addWidget(tools)
        save=QPushButton('Exportar JSON'); save.clicked.connect(self.export); bar.addWidget(save)
        inf=QPushButton('Plan de instalación INF'); inf.clicked.connect(self.inf); bar.addWidget(inf)
        self.fw=QPushButton("Analizar firmware"); self.fw.clicked.connect(self.firmware); bar.addWidget(self.fw)
        catalog=QPushButton("Inventario firmware"); catalog.clicked.connect(self.firmware_catalog); bar.addWidget(catalog)
        self.rec=QPushButton("Reinicio Android"); self.rec.clicked.connect(self.recovery); bar.addWidget(self.rec)
        self.bk=QPushButton('Copias de seguridad'); self.bk.clicked.connect(self.backup_dialog); bar.addWidget(self.bk); self.backup_worker=None
        body=QHBoxLayout(); layout.addLayout(body,1); self.menu=QListWidget(); self.menu.addItems(list(self.sections)); self.menu.setMaximumWidth(220); body.addWidget(self.menu)
        self.output=QPlainTextEdit(); self.output.setReadOnly(True); body.addWidget(self.output,1); self.menu.currentTextChanged.connect(self.render)
        self.progress=QProgressBar(); self.progress.setRange(0,1); self.progress.setValue(0); layout.addWidget(self.progress)
        self.log=QPlainTextEdit(); self.log.setReadOnly(True); self.log.setMaximumHeight(120); layout.addWidget(self.log); self.log.appendPlainText('Listo. Conecta un dispositivo y pulsa Detectar.'); self.menu.setCurrentRow(0)
        self.monitor=Monitor(); self.monitor_worker=None; self.monitor_events=[]
        bar2=QHBoxLayout(); layout.insertLayout(2,bar2)
        self.monitor_button=QPushButton('Monitor USB'); self.monitor_button.setCheckable(True); bar2.addWidget(self.monitor_button)
        self.monitor_timer=QTimer(self); self.monitor_timer.setInterval(2000); self.monitor_timer.timeout.connect(self.poll_usb)
        self.monitor_button.toggled.connect(self.toggle_monitor)
        self.log.document().setMaximumBlockCount(500)
        models=QPushButton('Modelos'); models.clicked.connect(self.models); bar2.addWidget(models)
        pixel=QPushButton('Google Pixel'); pixel.clicked.connect(self.pixel_dialog); bar2.addWidget(pixel)
        network=QPushButton('Network Unlock'); network.clicked.connect(lambda: open_network_unlock(self, self.report)); bar2.addWidget(network)
    def pixel_dialog(self):
        dialog=QDialog(self); dialog.setWindowTitle('Google Pixel'); dialog.resize(540,380)
        layout=QVBoxLayout(dialog)
        logo=QLabel('<span style="color:#4285F4;font-size:36px;font-weight:bold">G</span> &nbsp; Google Pixel')
        layout.addWidget(logo)
        info=QLabel('UNLOCK de operador — información y diagnóstico')
        info.setWordWrap(True); layout.addWidget(info)
        unlock=QPushButton('Información de liberación'); layout.addWidget(unlock)
        official=QPushButton('Gestionar liberación oficial'); official.clicked.connect(lambda: open_network_unlock(dialog, self.report)); layout.addWidget(official)
        details=QLabel('Android 14 y 15: compatibilidad reportada, no verificada en nuestro taller.\\nModelos reportados: Pixel 5, 8 y 9; no todos admiten oficialmente ambas versiones.\\nLiberación temporal: puede perderse tras reinicio, actualización o restablecimiento.\\nNo es una liberación oficial. Este módulo no modifica restricciones del sistema.')
        details.setWordWrap(True); details.hide(); layout.addWidget(details)
        unlock.clicked.connect(lambda: details.show())
        check=QPushButton('Comprobar versión declarada'); layout.addWidget(check)
        def check_version():
            model,ok=QInputDialog.getText(dialog,'Google Pixel','Modelo declarado (ej. Pixel 8)')
            if not ok: return
            version,ok=QInputDialog.getText(dialog,'Android','Versión instalada')
            if not ok: return
            result=assess('Google',model,version)
            QMessageBox.information(dialog,'Compatibilidad informativa',json.dumps(result,ensure_ascii=False,indent=2))
        check.clicked.connect(check_version)
        diagnostic=QPushButton('Consultar diagnóstico Android'); layout.addWidget(diagnostic)
        progress=QProgressBar(); progress.setRange(0,1); progress.hide(); layout.addWidget(progress)
        log=QPlainTextEdit(); log.setReadOnly(True); layout.addWidget(log)
        close=QPushButton('Cerrar'); close.clicked.connect(dialog.accept); layout.addWidget(close)
        def show_diagnostic():
            if self.worker and self.worker.isRunning():
                QMessageBox.warning(dialog,'Diagnóstico','Ya hay una consulta en curso.'); return
            diagnostic.setEnabled(False); close.setEnabled(False)
            progress.setRange(0,0); progress.show(); log.clear()
            log.appendPlainText('Consultando dispositivos Android...')
            worker=Scan(self.tools)
            dialog.scan_worker=worker
            def result(report):
                log.appendPlainText(json.dumps(report.get('android',[]),ensure_ascii=False,indent=2))
            def failure(message):
                log.appendPlainText('Error: '+message)
            def done():
                progress.setRange(0,1); progress.setValue(1); progress.hide()
                diagnostic.setEnabled(True); close.setEnabled(True)
            worker.result.connect(result); worker.failure.connect(failure); worker.finished.connect(done)
            worker.start()
        diagnostic.clicked.connect(show_diagnostic)
        def guard_close(event):
            worker=getattr(dialog,'scan_worker',None)
            if worker and worker.isRunning(): event.ignore()
            else: event.accept()
        dialog.closeEvent=guard_close
        dialog.finished.connect(lambda _: getattr(dialog,'scan_worker',None) and dialog.scan_worker.wait())
        dialog.exec()
    def models(self):
        query,ok=QInputDialog.getText(self,'Catálogo local','Marca, modelo o procesador (vacío: todos)')
        if not ok: return
        try: self.output.setPlainText(json.dumps(Catalog().search(query),ensure_ascii=False,indent=2))
        except Exception as exc: self.error(str(exc))
    def toggle_monitor(self, enabled):
        if enabled:
            self.monitor=Monitor(); self.monitor_timer.start(); self.poll_usb()
        else: self.monitor_timer.stop()
    def poll_usb(self):
        if self.monitor_worker and self.monitor_worker.isRunning(): return
        self.monitor_worker=MonitorScan(); self.monitor_worker.result.connect(self.monitor_result); self.monitor_worker.failure.connect(self.error); self.monitor_worker.start()
    def monitor_result(self, current):
        if not self.monitor_button.isChecked(): return
        events=self.monitor.update(current)
        self.monitor_events=(self.monitor_events+events)[-500:]
        self.report['monitor_usb']={'devices':list(current.values()),'events':self.monitor_events}
        for e in events:
            self.log.appendPlainText(e['time']+' '+e['event']+' '+str(e['device'].get('name','')))
        if self.menu.currentItem().text()=='Monitor USB': self.render('Monitor USB')
    def backup_dialog(self):
        if self.backup_worker and self.backup_worker.isRunning(): return
        action,ok=QInputDialog.getItem(self,'Respaldo','Operación',['Crear copia','Restaurar copia'],0,False)
        if not ok: return
        serial,ok=QInputDialog.getText(self,'Respaldo','Serie exacta del dispositivo autorizado')
        if not ok or not serial: return
        tool=self.tools/'adb.exe' if self.tools else 'adb'
        if action=='Crear copia':
            folder,ok=QInputDialog.getItem(self,'Respaldo','Carpeta',list(FOLDERS),0,False)
            if not ok: return
            path=QFileDialog.getExistingDirectory(self,'Destino local privado')
            if not path: return
            args=(backup,serial,folder,Path(path)/('RA_backup_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')),True,tool)
        else:
            path=QFileDialog.getExistingDirectory(self,'Carpeta con manifest.json')
            if not path: return
            args=(restore,serial,path,True,tool)
        if QMessageBox.question(self,'Confirmar',f'{action} para {serial}? Confirma permiso del propietario.',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes: return
        self.bk.setEnabled(False); self.backup_worker=BackupWorker(args)
        self.backup_worker.result.connect(lambda r: self.output.setPlainText(json.dumps(r,ensure_ascii=False,indent=2)))
        self.backup_worker.failure.connect(self.error)
        self.backup_worker.finished.connect(lambda: self.bk.setEnabled(True))
        self.backup_worker.start()
    def choose_tools(self):
        path=QFileDialog.getExistingDirectory(self,'Carpeta Android Platform-Tools');
        if path:
            candidate=Path(path)
            if not all((candidate / n).is_file() for n in ('adb.exe','fastboot.exe')):
                self.error('La carpeta debe contener adb.exe y fastboot.exe'); return
            self.tools=candidate; self.log.appendPlainText('Platform-Tools: '+path)
    def start(self):
        if self.worker and self.worker.isRunning(): return
        self.scan.setEnabled(False); self.progress.setRange(0,0); self.log.appendPlainText('Iniciando diagnóstico...'); self.worker=Scan(self.tools); self.worker.result.connect(self.complete); self.worker.failure.connect(self.error); self.worker.finished.connect(self.finished); self.worker.start()
    def complete(self, report):
        report['monitor_usb']=self.report.get('monitor_usb',{}); self.report=report; self.render(self.menu.currentItem().text()); self.log.appendPlainText('Consulta finalizada. Revisa los errores de cada módulo.')
    def error(self, msg): self.log.appendPlainText('Error: '+msg)
    def finished(self): self.progress.setRange(0,1); self.progress.setValue(0); self.scan.setEnabled(True)
    def render(self, name):
        key=self.sections.get(name); data=self.report if key is None else self.report.get(key,[]); self.output.setPlainText(json.dumps(data,ensure_ascii=False,indent=2))
    def export(self):
        path,_=QFileDialog.getSaveFileName(self,'Exportar informe','diagnostico.json','JSON (*.json)');
        if path:
            try: Path(path).write_text(json.dumps(self.report,ensure_ascii=False,indent=2),encoding='utf-8')
            except OSError as exc: self.error(str(exc))
    def inf(self):
        path,_=QFileDialog.getOpenFileName(self,'Seleccionar INF','','INF (*.inf)');
        if path:
            try: self.output.setPlainText(json.dumps(package_plan(path),indent=2))
            except (OSError,ValueError) as exc: self.error(str(exc))
    def firmware_catalog(self):
        if self.firmware_worker and self.firmware_worker.isRunning(): return
        path=QFileDialog.getExistingDirectory(self,"Directorio de firmware")
        if not path: return
        self.fw.setEnabled(False)
        self.firmware_worker=CatalogWorker((path,))
        self.firmware_worker.result.connect(self.firmware_result)
        self.firmware_worker.failure.connect(self.error)
        self.firmware_worker.finished.connect(lambda: self.fw.setEnabled(True))
        self.firmware_worker.start()
    def firmware(self):
        if self.firmware_worker and self.firmware_worker.isRunning(): return
        path,_=QFileDialog.getOpenFileName(self,"Seleccionar firmware")
        if not path: return
        values=[]
        for label in ("SHA-256 oficial (opcional)","Modelo del dispositivo (opcional)","Modelo declarado del firmware (opcional)"):
            value,ok=QInputDialog.getText(self,"Diagnóstico",label)
            if not ok: return
            values.append(value)
        self.fw.setEnabled(False)
        self.firmware_worker=FirmwareScan((path,*values))
        self.firmware_worker.result.connect(self.firmware_result)
        self.firmware_worker.failure.connect(self.error)
        self.firmware_worker.finished.connect(lambda: self.fw.setEnabled(True))
        self.firmware_worker.start()
    def firmware_result(self, report):
        self.output.setPlainText(json.dumps(report,ensure_ascii=False,indent=2))
        self.log.appendPlainText("Análisis local finalizado. Escritura no autorizada.")
    def recovery(self):
        if self.recovery_worker and self.recovery_worker.isRunning(): return
        transport,ok=QInputDialog.getItem(self,"Reinicio","Transporte",list(ACTIONS),0,False)
        if not ok: return
        serial,ok=QInputDialog.getText(self,"Reinicio","Serie exacta del dispositivo (ver diagnóstico)")
        if not ok or not serial: return
        mode,ok=QInputDialog.getItem(self,"Reinicio","Modo",list(ACTIONS[transport]),0,False)
        if not ok: return
        if QMessageBox.question(self,"Confirmar",f"Reiniciar {serial} mediante {transport} en modo {mode}? Guarda tu trabajo antes de continuar.",QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes: return
        tool=self.tools/(transport+".exe") if self.tools else transport
        self.rec.setEnabled(False)
        self.recovery_worker=RecoveryWorker((transport,serial,mode,True,tool))
        self.recovery_worker.result.connect(self.recovery_result)
        self.recovery_worker.failure.connect(self.error)
        self.recovery_worker.finished.connect(lambda: self.rec.setEnabled(True))
        self.recovery_worker.start()
    def recovery_result(self, report):
        self.output.setPlainText(json.dumps(report,ensure_ascii=False,indent=2))
        self.log.appendPlainText("Comando aceptado; destino del reinicio no verificado.")
    def closeEvent(self,event):
        self.monitor_timer.stop()
        if (self.monitor_worker and self.monitor_worker.isRunning()) or (self.backup_worker and self.backup_worker.isRunning()) or (self.worker and self.worker.isRunning()) or (self.firmware_worker and self.firmware_worker.isRunning()) or (self.recovery_worker and self.recovery_worker.isRunning()): self.log.appendPlainText('Espera a que termine la consulta.'); event.ignore(); self.monitor_button.setChecked(False)
        else: event.accept()

if __name__=='__main__':
    app=QApplication([]); app.setStyle('Fusion'); app.setStyleSheet('QWidget {background:#111827;color:#e5e7eb;font-size:14px;} QPushButton {background:#164e63;padding:9px;border-radius:5px;} QPushButton:disabled {color:#64748b;} QPlainTextEdit,QListWidget {background:#0b1220;border:1px solid #334155;} QListWidget::item {padding:9px;} QListWidget::item:selected {background:#155e75;}'); window=Window(); window.show(); app.exec()
