from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QWidget, QScrollArea, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal

from core.models import ProjectRepository, StoryRepository
from ui.icons import fa_pixmap
from ui.widgets.common import FormRow


class _ProjectCombo(QComboBox):
    """Ignora la rueda para no cambiar el proyecto al desplazar la lista."""
    def wheelEvent(self, event):
        event.ignore()


class _StepRow(QWidget):
    move = pyqtSignal(object, int)
    removed = pyqtSignal(object)

    def __init__(self, projects, label="", project_id=None, parent=None):
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)

        self.label_input = QLineEdit(label)
        self.label_input.setPlaceholderText("Nombre del paso...")
        row.addWidget(self.label_input, 2)

        self.project_combo = _ProjectCombo()
        self.project_combo.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.project_combo.addItem("— Sin tarjeta —", None)
        for p in projects:
            self.project_combo.addItem(p.title, p.id)
        idx = self.project_combo.findData(project_id) if project_id is not None else 0
        self.project_combo.setCurrentIndex(max(idx, 0))
        row.addWidget(self.project_combo, 3)

        for cp, tip, cb in [
            (0xF077, "Subir", lambda: self.move.emit(self, -1)),
            (0xF078, "Bajar", lambda: self.move.emit(self, 1)),
            (0xF00D, "Quitar paso", lambda: self.removed.emit(self)),
        ]:
            btn = QPushButton()
            btn.setIcon(fa_pixmap(cp, 14, "#8B8B93"))
            btn.setObjectName("icon_btn")
            btn.setFixedSize(26, 26)
            btn.setAutoDefault(False)
            btn.setToolTip(tip)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, f=cb: f())
            row.addWidget(btn)

    def value(self):
        """(label, project_id), o None si la fila está vacía."""
        project_id = self.project_combo.currentData()
        label = self.label_input.text().strip()
        if not label and project_id is not None:
            label = self.project_combo.currentText()
        return (label, project_id) if label else None


class StoryFormDialog(QDialog):
    def __init__(self, story=None, parent=None):
        super().__init__(parent)
        self._story_id = story["id"] if story else None
        self._projects = sorted(ProjectRepository.get_all(), key=lambda p: p.title.lower())
        self._rows = []
        self.setWindowTitle("Editar Historia" if story else "Nueva Historia")
        self.resize(760, 560)
        self._build_ui()

        if story:
            self.title_input.setText(story["title"])
            self.desc_input.setText(story["description"] or "")
            for step in story["steps"]:
                self._add_row(step["label"], step["project_id"])
        else:
            for _ in range(3):
                self._add_row()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Ej.: Cadena de evidencia")
        layout.addWidget(FormRow("TÍTULO *", self.title_input))

        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("Qué cuenta esta historia, en una frase (opcional)")
        layout.addWidget(FormRow("DESCRIPCIÓN", self.desc_input))

        steps_lbl = QLabel("PASOS, EN ORDEN")
        steps_lbl.setStyleSheet("font-size: 11px; font-weight: 600; color: #6B6B73; letter-spacing: 0.5px;")
        layout.addWidget(steps_lbl)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        container = QWidget()
        outer = QVBoxLayout(container)
        outer.setContentsMargins(0, 0, 8, 0)
        self._rows_layout = QVBoxLayout()
        self._rows_layout.setSpacing(8)
        outer.addLayout(self._rows_layout)
        outer.addStretch()
        scroll.setWidget(container)
        layout.addWidget(scroll, 1)

        buttons = QHBoxLayout()
        add_btn = QPushButton("+ Agregar paso")
        add_btn.setAutoDefault(False)
        add_btn.clicked.connect(lambda: self._add_row(focus=True))
        buttons.addWidget(add_btn)
        buttons.addStretch()
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.setAutoDefault(False)
        cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(cancel_btn)
        save_btn = QPushButton("Guardar")
        save_btn.setObjectName("primary_btn")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self._save)
        buttons.addWidget(save_btn)
        layout.addLayout(buttons)

    def _add_row(self, label="", project_id=None, focus=False):
        row = _StepRow(self._projects, label, project_id)
        row.move.connect(self._move_row)
        row.removed.connect(self._remove_row)
        self._rows.append(row)
        self._rows_layout.addWidget(row)
        if focus:
            row.label_input.setFocus()

    def _move_row(self, row, delta):
        old = self._rows.index(row)
        new = old + delta
        if 0 <= new < len(self._rows):
            self._rows.insert(new, self._rows.pop(old))
            self._rows_layout.removeWidget(row)
            self._rows_layout.insertWidget(new, row)

    def _remove_row(self, row):
        self._rows.remove(row)
        self._rows_layout.removeWidget(row)
        row.deleteLater()

    def _save(self):
        title = self.title_input.text().strip()
        steps = [v for v in (r.value() for r in self._rows) if v]
        if not title or not steps:
            QMessageBox.warning(
                self, "Faltan datos", "La historia necesita un título y al menos un paso.")
            return
        StoryRepository.save(self._story_id, title, self.desc_input.text().strip(), steps)
        self.accept()
