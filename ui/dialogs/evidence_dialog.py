import os

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTextEdit, QComboBox, QWidget, QFileDialog
)
from PyQt6.QtCore import Qt
from core.models import EvidenceRepository
from ui.widgets.common import FormRow
from utils.helpers import copy_evidence_file, resolve_evidence_path


class EvidenceDialog(QDialog):
    def __init__(self, project_id, parent=None):
        super().__init__(parent)
        self._project_id = project_id
        self._copied_path = ""
        self.setWindowTitle("Agregar Evidencia")
        self.setMinimumWidth(520)
        self.setStyleSheet("QDialog { background: #0F0F10; }")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QWidget()
        header.setFixedHeight(52)
        header.setStyleSheet("background: #0A0A0B; border-bottom: 1px solid #1E1E22;")
        h = QHBoxLayout(header)
        h.setContentsMargins(20, 0, 20, 0)
        title = QLabel("Nueva Evidencia")
        title.setStyleSheet("font-family: \"General Sans\"; font-size: 14px; font-weight: 700; color: #E7ECEF;")
        h.addWidget(title)
        layout.addWidget(header)

        form = QWidget()
        fl = QVBoxLayout(form)
        fl.setContentsMargins(24, 20, 24, 20)
        fl.setSpacing(16)

        self.type_combo = QComboBox()
        for t in ["Captura", "Documento", "Diagrama", "Video", "Resultado"]:
            self.type_combo.addItem(t, t)
        fl.addWidget(FormRow("TIPO", self.type_combo))

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Nombre de la evidencia...")
        fl.addWidget(FormRow("T\u00CDTULO *", self.title_input))

        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("Descripci\u00F3n o contexto...")
        self.desc_input.setFixedHeight(80)
        fl.addWidget(FormRow("DESCRIPCI\u00D3N", self.desc_input))

        # File row
        file_row = QHBoxLayout()
        file_row.setSpacing(8)
        self.file_input = QLineEdit()
        self.file_input.setPlaceholderText("Seleccionar archivo...")
        self.file_input.setReadOnly(True)
        file_row.addWidget(self.file_input, 1)

        browse_btn = QPushButton("Examinar...")
        browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        browse_btn.clicked.connect(self._browse_file)
        file_row.addWidget(browse_btn)

        file_container = QWidget()
        f_layout = QVBoxLayout(file_container)
        f_layout.setContentsMargins(0, 0, 0, 0)
        f_layout.setSpacing(5)
        lbl = QLabel("ARCHIVO")
        lbl.setStyleSheet("font-size: 11px; font-weight: 600; color: #6B6B73; letter-spacing: 0.5px;")
        f_layout.addWidget(lbl)
        f_layout.addLayout(file_row)
        fl.addWidget(file_container)

        layout.addWidget(form)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(24, 0, 24, 20)
        btn_row.addStretch()

        cancel = QPushButton("Cancelar")
        cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel.clicked.connect(self.reject)
        btn_row.addWidget(cancel)

        save = QPushButton("Guardar")
        save.setCursor(Qt.CursorShape.PointingHandCursor)
        save.clicked.connect(self._save)
        btn_row.addWidget(save)

        layout.addLayout(btn_row)
        layout.addStretch()

    def _browse_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar archivo de evidencia",
            "", "Todos los archivos (*.*)"
        )
        if path:
            self._copied_path = path
            self.file_input.setText(os.path.basename(path))

    def _save(self):
        from PyQt6.QtWidgets import QMessageBox
        title = self.title_input.text().strip()
        if not title:
            QMessageBox.warning(self, "Campo requerido", "El t\u00EDtulo es obligatorio.")
            return

        file_path = ""
        if self._copied_path:
            file_path = copy_evidence_file(self._copied_path, self._project_id)

        EvidenceRepository.add(
            project_id=self._project_id,
            ev_type=self.type_combo.currentData(),
            title=title,
            description=self.desc_input.toPlainText().strip(),
            file_path=file_path,
            url=""
        )
        self.accept()
