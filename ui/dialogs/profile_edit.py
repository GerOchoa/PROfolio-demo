import os
import shutil

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QWidget, QLabel,
    QPushButton, QLineEdit, QTextEdit, QFrame, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QPainter, QPainterPath
import config
from utils.helpers import resource_path


def _round_pixmap(pixmap, size):
    scaled = pixmap.scaled(
        size, size,
        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation,
    )
    if scaled.width() != size or scaled.height() != size:
        x = (scaled.width() - size) // 2
        y = (scaled.height() - size) // 2
        scaled = scaled.copy(x, y, size, size)
    result = QPixmap(size, size)
    result.fill(Qt.GlobalColor.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    path = QPainterPath()
    path.addEllipse(0, 0, size, size)
    painter.setClipPath(path)
    painter.drawPixmap(0, 0, scaled)
    painter.end()
    return result


class ProfileEditDialog(QDialog):
    saved = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Editar Perfil")
        self.setMinimumWidth(560)
        self.setModal(True)
        self._pending_photo = None
        self._build_ui()

    # ── helpers ───────────────────────────────────────────────

    def _labeled_field(self, label_text, value="", placeholder="", multiline=False):
        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)

        lbl = QLabel(label_text)
        lbl.setStyleSheet(
            "font-size: 10px; font-weight: 600; color: #6B6B73; letter-spacing: 0.8px;"
        )
        lay.addWidget(lbl)

        if multiline:
            field = QTextEdit()
            field.setPlainText(value)
            field.setFixedHeight(90)
            if placeholder:
                field.setPlaceholderText(placeholder)
        else:
            field = QLineEdit(value)
            if placeholder:
                field.setPlaceholderText(placeholder)

        lay.addWidget(field)
        return container, field

    def _current_photo_path(self):
        return resource_path(config.ASSETS.get("profile_photo", "assets/profile/photo.png"))

    def _load_avatar_preview(self, path=None):
        target = path or self._current_photo_path()
        if target and os.path.exists(target):
            px = QPixmap(target)
            if not px.isNull():
                self._avatar_preview.setStyleSheet("")
                self._avatar_preview.setText("")
                self._avatar_preview.setPixmap(_round_pixmap(px, 72))
                return
        p = config.PROFILE
        initials = (
            f"{p.get('first_name', '?')[0]}{p.get('last_name', '?')[0]}".upper()
        )
        self._avatar_preview.setText(initials)
        self._avatar_preview.setStyleSheet("""
            QLabel {
                font-family: "General Sans";
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #ED5D5C, stop:1 #C94A4A);
                color: #0F0F10;
                border-radius: 36px;
                font-size: 18px;
                font-weight: 700;
            }
        """)

    # ── build ─────────────────────────────────────────────────

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(16)

        # Header
        header = QLabel("Editar Perfil")
        header.setStyleSheet(
            'font-family: "General Sans"; font-size: 20px; font-weight: 700; color: #ED5D5C;'
        )
        layout.addWidget(header)

        sub = QLabel("Los cambios se guardan localmente y se reflejan de inmediato.")
        sub.setStyleSheet("font-size: 11px; color: #6B6B73;")
        sub.setWordWrap(True)
        layout.addWidget(sub)

        sep = QFrame()
        sep.setObjectName("hairline")
        layout.addWidget(sep)

        # Foto de perfil
        photo_row = QHBoxLayout()
        photo_row.setSpacing(16)

        self._avatar_preview = QLabel()
        self._avatar_preview.setFixedSize(72, 72)
        self._avatar_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._load_avatar_preview()
        photo_row.addWidget(self._avatar_preview)

        photo_info = QVBoxLayout()
        photo_info.setSpacing(6)
        photo_label = QLabel("FOTO DE PERFIL")
        photo_label.setStyleSheet(
            "font-size: 10px; font-weight: 600; color: #6B6B73; letter-spacing: 0.8px;"
        )
        photo_info.addWidget(photo_label)

        self._photo_name_lbl = QLabel()
        photo_path = self._current_photo_path()
        if photo_path and os.path.exists(photo_path):
            self._photo_name_lbl.setText(os.path.basename(photo_path))
        else:
            self._photo_name_lbl.setText("Sin foto cargada")
        self._photo_name_lbl.setStyleSheet("font-size: 10px; color: #4A4A52;")
        photo_info.addWidget(self._photo_name_lbl)

        change_btn = QPushButton("Seleccionar foto...")
        change_btn.setFixedHeight(30)
        change_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        change_btn.clicked.connect(self._change_photo)
        photo_info.addWidget(change_btn)
        photo_info.addStretch()

        photo_row.addLayout(photo_info)
        photo_row.addStretch()
        layout.addLayout(photo_row)

        sep2 = QFrame()
        sep2.setObjectName("hairline")
        layout.addWidget(sep2)

        p = config.PROFILE

        # Nombre / Apellido
        name_row = QHBoxLayout()
        name_row.setSpacing(12)
        fn_w, self.first_name = self._labeled_field("NOMBRE", p.get("first_name", ""))
        ln_w, self.last_name  = self._labeled_field("APELLIDO", p.get("last_name", ""))
        name_row.addWidget(fn_w)
        name_row.addWidget(ln_w)
        layout.addLayout(name_row)

        # Título
        ti_w, self.title_field = self._labeled_field(
            "TÍTULO / ROL", p.get("title", ""), "Ej: Data Scientist, Consultor"
        )
        layout.addWidget(ti_w)

        # Teléfono / Email
        contact_row = QHBoxLayout()
        contact_row.setSpacing(12)
        ph_w, self.phone = self._labeled_field("TELÉFONO", p.get("phone", ""))
        em_w, self.email = self._labeled_field("EMAIL", p.get("email", ""))
        contact_row.addWidget(ph_w)
        contact_row.addWidget(em_w)
        layout.addLayout(contact_row)

        # Acerca de
        ab_w, self.about = self._labeled_field(
            "ACERCA DE", p.get("about", ""),
            "Breve descripción profesional...", multiline=True
        )
        layout.addWidget(ab_w)

        sep3 = QFrame()
        sep3.setObjectName("hairline")
        layout.addWidget(sep3)

        # Botones
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        cancel_btn = QPushButton("Cancelar")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        save_btn = QPushButton("Guardar cambios")
        save_btn.setObjectName("primary_btn")
        save_btn.setFixedHeight(36)
        save_btn.clicked.connect(self._save)
        btn_row.addWidget(save_btn)

        layout.addLayout(btn_row)

    # ── slots ─────────────────────────────────────────────────

    def _change_photo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar foto de perfil", "",
            "Imágenes (*.png *.jpg *.jpeg *.bmp *.webp)"
        )
        if not path:
            return
        self._pending_photo = path
        self._load_avatar_preview(path)
        self._photo_name_lbl.setText(os.path.basename(path))

    def _save(self):
        # Copiar foto si hay una pendiente
        if self._pending_photo and os.path.exists(self._pending_photo):
            dest = self._current_photo_path()
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(self._pending_photo, dest)

        data = {
            "first_name": self.first_name.text().strip(),
            "last_name":  self.last_name.text().strip(),
            "title":      self.title_field.text().strip(),
            "phone":      self.phone.text().strip(),
            "email":      self.email.text().strip(),
            "about":      self.about.toPlainText().strip(),
        }
        config.save_profile(data)
        config.PROFILE.update(data)
        self.saved.emit()
        self.accept()
