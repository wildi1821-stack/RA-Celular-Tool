"""Network Unlock dialog: carrier-authorized requests, manual results."""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QComboBox,
    QLineEdit, QCheckBox, QPushButton, QPlainTextEdit, QMessageBox)
from core.network_unlock import (STATES, NEXT, pixel_devices, history_path,
    read_cases, create_case, advance_case)

def open_network_unlock(parent, report):
    dialog = QDialog(parent)
    dialog.setWindowTitle("Google Pixel | Network Unlock oficial")
    dialog.resize(650, 600)
    layout = QVBoxLayout(dialog)
    explanation = QLabel("Diagnóstico y gestión de liberación autorizada. No cambia el teléfono ni determina automáticamente su bloqueo de red. Primero detecta un Pixel con ADB autorizado.")
    explanation.setWordWrap(True)
    layout.addWidget(explanation)
    devices = pixel_devices(report)
    device_picker = QComboBox()
    for index, device in enumerate(devices, 1):
        device_picker.addItem(f"{index}. {device['model']} | Android {device['android']}", device)
    if not devices:
        device_picker.addItem("No hay Pixel autorizado en el último escaneo")
    layout.addWidget(device_picker)
    carrier = QLineEdit()
    carrier.setMaxLength(100)
    carrier.setPlaceholderText("Operador original (no escribir IMEI ni información personal)")
    layout.addWidget(carrier)
    consent = QCheckBox("Confirmo autorización del titular para gestionar la liberación")
    layout.addWidget(consent)
    create = QPushButton("Preparar solicitud")
    create.setEnabled(bool(devices))
    layout.addWidget(create)
    guide = QLabel("Solicita la liberación por el canal oficial del operador original. Sigue sus instrucciones; tras su aprobación, comprueba otra SIM activa y registra el resultado manualmente. No ingreses aquí códigos de desbloqueo ni datos del cliente.")
    guide.setWordWrap(True)
    layout.addWidget(guide)
    layout.addWidget(QLabel("Historial local de casos (resultados declarados, no verificados)"))
    cases = QComboBox()
    layout.addWidget(cases)
    status = QComboBox()
    layout.addWidget(status)
    update = QPushButton("Registrar resultado del operador o de la prueba")
    layout.addWidget(update)
    history = QPlainTextEdit()
    history.setReadOnly(True)
    layout.addWidget(history)
    close = QPushButton("Cerrar")
    close.clicked.connect(dialog.accept)
    layout.addWidget(close)
    path = history_path()
    def refresh_status():
        case = cases.currentData()
        status.clear()
        if case:
            for state in NEXT[case["state"]]:
                status.addItem(STATES[state], state)
            history.setPlainText("\n".join(f"{event.get('time', '')} — {STATES.get(event.get('state'), 'Desconocido')} (declarado)" for event in case["events"]))
        else:
            history.clear()
        update.setEnabled(status.count() > 0)
    def refresh(selected_id=None):
        records = read_cases(path)
        cases.blockSignals(True)
        cases.clear()
        for case in reversed(records):
            cases.addItem(f"{case['id']} | {case['model']} | {case['carrier']} | {STATES[case['state']]}", case)
        if selected_id:
            for i in range(cases.count()):
                if cases.itemData(i)["id"] == selected_id:
                    cases.setCurrentIndex(i)
                    break
        cases.blockSignals(False)
        refresh_status()
    def save_new():
        try:
            if not device_picker.currentData():
                raise ValueError("Detecta primero un Pixel autorizado.")
            case = create_case(path, device_picker.currentData(), carrier.text(), consent.isChecked())
            refresh(case["id"])
            carrier.clear()
            consent.setChecked(False)
            QMessageBox.information(dialog, "Solicitud", f"Caso {case['id']} preparado localmente. Aún no se ha enviado al operador.")
        except (OSError, ValueError) as exc:
            QMessageBox.warning(dialog, "Network Unlock", str(exc))
    def save_update():
        try:
            case = cases.currentData()
            state = status.currentData()
            if not case or not state:
                return
            if QMessageBox.question(dialog, "Confirmar registro",
                    "¿Confirmas que este resultado fue comunicado por el operador o comprobado por ti?") != QMessageBox.StandardButton.Yes:
                return
            advance_case(path, case["id"], state)
            refresh(case["id"])
        except (OSError, ValueError) as exc:
            QMessageBox.warning(dialog, "Network Unlock", str(exc))
    create.clicked.connect(save_new)
    update.clicked.connect(save_update)
    cases.currentIndexChanged.connect(refresh_status)
    try:
        refresh()
    except (OSError, ValueError) as exc:
        QMessageBox.warning(dialog, "Historial", str(exc))
        create.setEnabled(False)
        update.setEnabled(False)
    dialog.exec()
