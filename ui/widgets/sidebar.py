import os

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QPainter, QPainterPath, QIcon
import config
from config import PROFILE, ASSETS
from utils.helpers import resource_path
from core.models import ProjectRepository
from ui.icons import FAIcon, fa_pixmap


NAV_ITEMS = [
    ("dashboard", 0xF58D, "Proyectos"),
    ("stories", 0xF542, "Historias"),
    ("taxonomy", 0xF02C, "Etiquetas"),
]


def _load_pixmap(asset_key):
    rel = ASSETS.get(asset_key)
    if not rel:
        return None
    path = resource_path(rel)
    if not os.path.exists(path):
        return None
    px = QPixmap(path)
    if px.isNull():
        return None
    return px


def _round_pixmap(pixmap, size):
    scaled = pixmap.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                           Qt.TransformationMode.SmoothTransformation)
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


class Sidebar(QWidget):
    nav_changed = pyqtSignal(str)
    export_pdf = pyqtSignal()
    edit_profile = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self._buttons = {}
        self._current = None
        self._stat_labels = []

        # Referencias a labels del perfil para refresh dinámico
        self._name_label = None
        self._title_label = None
        self._email_val = None
        self._phone_val = None
        self._about_lbl = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Logo / App name
        self._build_logo(layout)
        # Profile block
        self._build_profile(layout)
        # Navigation
        self._build_nav(layout)
        layout.addStretch()
        # PDF Export button
        self._build_pdf_export(layout)
        # Stats footer
        self._build_stats_footer(layout)

        self.set_active("dashboard")

    def _build_logo(self, layout):
        logo_w = QWidget()
        logo_w.setFixedHeight(56)
        logo_w.setStyleSheet("background: #0A0A0B; border-bottom: 1px solid #1A1A1E;")
        logo_layout = QHBoxLayout(logo_w)
        logo_layout.setContentsMargins(14, 0, 14, 0)
        logo_layout.setSpacing(0)

        logo_px = _load_pixmap("logo_full")
        if logo_px:
            logo_img = QLabel()
            scaled = logo_px.scaledToHeight(36, Qt.TransformationMode.SmoothTransformation)
            if scaled.width() > 192:
                scaled = logo_px.scaledToWidth(192, Qt.TransformationMode.SmoothTransformation)
            logo_img.setPixmap(scaled)
            logo_img.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)
            logo_layout.addWidget(logo_img)
        else:
            dot = FAIcon(0xF1C0, size=16, color="#ED5D5C")
            logo_layout.addWidget(dot)
            app_name = QLabel("KnowledgeBase")
            app_name.setStyleSheet(
                "font-family: \"General Sans\"; font-size: 13px; font-weight: 700; color: #E7ECEF; letter-spacing: 0.5px;"
            )
            logo_layout.addWidget(app_name)

        logo_layout.addStretch()
        layout.addWidget(logo_w)

    def _build_profile(self, layout):
        profile_w = QWidget()
        profile_w.setStyleSheet("background: #0A0A0B; padding: 0;")
        profile_layout = QVBoxLayout(profile_w)
        profile_layout.setContentsMargins(16, 16, 16, 12)
        profile_layout.setSpacing(4)

        avatar_row = QHBoxLayout()
        avatar_size = 80

        photo_px = _load_pixmap("profile_photo")
        icon_px = _load_pixmap("logo_icon")

        if photo_px:
            avatar = QLabel()
            avatar.setPixmap(_round_pixmap(photo_px, avatar_size))
            avatar.setFixedSize(avatar_size, avatar_size)
        elif icon_px:
            avatar = QLabel()
            scaled_icon = icon_px.scaled(avatar_size, avatar_size,
                                         Qt.AspectRatioMode.KeepAspectRatio,
                                         Qt.TransformationMode.SmoothTransformation)
            avatar.setPixmap(scaled_icon)
            avatar.setFixedSize(avatar_size, avatar_size)
            avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        else:
            initials = (
                f"{PROFILE['first_name'][0]}{PROFILE['last_name'][0]}".upper()
            )
            avatar = QLabel(initials)
            avatar.setFixedSize(avatar_size, avatar_size)
            avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
            avatar.setStyleSheet("""
                QLabel {
                    font-family: "General Sans";
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 #ED5D5C, stop:1 #C94A4A);
                    color: #0F0F10;
                    border-radius: 20px;
                    font-size: 13px;
                    font-weight: 700;
                }
            """)

        self._avatar_label = avatar
        self._avatar_size = avatar_size
        avatar_row.addWidget(avatar)
        avatar_row.addStretch()

        # star = FAIcon(0xF005, size=12, color="#ED5D5C")
        # star.setToolTip("Perfil activo")
        # avatar_row.addWidget(star)
        profile_layout.addLayout(avatar_row)

        # Nombre + botón editar
        name_row = QHBoxLayout()
        name_row.setSpacing(4)
        self._name_label = QLabel(
            f"{PROFILE['first_name']} {PROFILE['last_name']}"
        )
        self._name_label.setStyleSheet(
            'font-family: "General Sans"; font-size: 15px; '
            'font-weight: 700; color: #E7ECEF; margin-top: 6px;'
        )
        self._name_label.setWordWrap(True)
        name_row.addWidget(self._name_label)

        edit_btn = QPushButton()
        edit_btn.setIcon(fa_pixmap(0xF044, 10, "#3A3A42"))
        edit_btn.setObjectName("icon_btn")
        edit_btn.setFixedSize(22, 22)
        edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_btn.setToolTip("Editar perfil")
        edit_btn.clicked.connect(self.edit_profile.emit)
        name_row.addWidget(edit_btn)
        name_row.addStretch()
        profile_layout.addLayout(name_row)

        self._title_label = QLabel(PROFILE["title"])
        self._title_label.setStyleSheet("font-size: 10px; color: #6B6B73;")
        self._title_label.setWordWrap(True)
        profile_layout.addWidget(self._title_label)

        sep1 = QFrame()
        sep1.setObjectName("hairline")
        profile_layout.addWidget(sep1)

        for codepoint, key in [(0xF0E0, "email"), (0xF095, "phone")]:
            row = QHBoxLayout()
            row.setSpacing(6)
            ico = FAIcon(codepoint, size=10, color="#6B6B73")
            val = QLabel(PROFILE[key])
            val.setStyleSheet("font-size: 10px; color: #6B6B73;")
            val.setWordWrap(True)
            row.addWidget(ico)
            row.addWidget(val, 1)
            profile_layout.addLayout(row)
            if key == "email":
                self._email_val = val
            else:
                self._phone_val = val

        if PROFILE.get("about"):
            sep2 = QFrame()
            sep2.setObjectName("hairline")
            profile_layout.addWidget(sep2)

            self._about_lbl = QLabel(PROFILE["about"])
            self._about_lbl.setStyleSheet("font-size: 10px; color: #4A4A52;")
            self._about_lbl.setWordWrap(True)
            profile_layout.addWidget(self._about_lbl)

        layout.addWidget(profile_w)

    def _build_nav(self, layout):
        nav_sep = QFrame()
        nav_sep.setObjectName("hairline")
        layout.addWidget(nav_sep)

        nav_w = QWidget()
        nav_layout = QVBoxLayout(nav_w)
        nav_layout.setContentsMargins(8, 8, 8, 8)
        nav_layout.setSpacing(2)

        nav_title = QLabel("NAVEGACI\u00D3N")
        nav_title.setStyleSheet("font-size: 9px; font-weight: 600; color: #3A3A42; letter-spacing: 1.5px; padding: 0 8px 6px;")
        nav_layout.addWidget(nav_title)

        for key, cp, label in NAV_ITEMS:
            btn = QPushButton(f"  {label}")
            btn.setIcon(fa_pixmap(cp, 14))
            btn.setObjectName("nav_btn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setProperty("active", "false")
            btn.clicked.connect(lambda checked, k=key: self._navigate(k))
            nav_layout.addWidget(btn)
            self._buttons[key] = btn

        layout.addWidget(nav_w)

    def _build_pdf_export(self, layout):
        btn_w = QWidget()
        btn_layout = QVBoxLayout(btn_w)
        btn_layout.setContentsMargins(16, 4, 16, 4)

        pdf_btn = QPushButton("  Exportar PDF")
        pdf_btn.setIcon(fa_pixmap(0xF1C1, 14, "#0F7173"))
        pdf_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        pdf_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #0F7173;
                border: 1px solid #0F7173;
                border-radius: 8px;
                padding: 10px 16px;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #0F7173;
                color: #0F0F10;
            }
        """)
        pdf_btn.clicked.connect(self.export_pdf.emit)
        btn_layout.addWidget(pdf_btn)

        layout.addWidget(btn_w)

    def _build_stats_footer(self, layout):
        stats = ProjectRepository.get_stats()

        footer = QWidget()
        footer.setStyleSheet("background: #0A0A0B;")
        f_layout = QVBoxLayout(footer)
        f_layout.setContentsMargins(16, 8, 16, 16)
        f_layout.setSpacing(8)

        sep = QFrame()
        sep.setObjectName("hairline")
        f_layout.addWidget(sep)

        stat_items = [
            ("total", "Proyectos"),
            ("featured", "Destacados"),
            ("technologies", "Tecnolog\u00EDas"),
            ("skills", "Habilidades"),
        ]

        for key, label in stat_items:
            row = QHBoxLayout()
            row.setSpacing(6)

            val = QLabel(str(stats.get(key, 0)))
            val.setObjectName("sidebar_stat_value")
            self._stat_labels.append(val)
            row.addWidget(val)

            lbl = QLabel(label)
            lbl.setObjectName("sidebar_stat_label")
            row.addWidget(lbl)

            row.addStretch()
            f_layout.addLayout(row)

        version = QLabel("v1.0.0")
        version.setStyleSheet("font-size: 9px; color: #2A2A2E; margin-top: 4px;")
        f_layout.addWidget(version)

        layout.addWidget(footer)

    def refresh_stats(self):
        stats = ProjectRepository.get_stats()
        keys = ["total", "featured", "technologies", "skills"]
        for i, key in enumerate(keys):
            if i < len(self._stat_labels):
                self._stat_labels[i].setText(str(stats.get(key, 0)))

    def refresh_profile(self):
        p = config.PROFILE
        if self._name_label:
            self._name_label.setText(
                f"{p.get('first_name', '')} {p.get('last_name', '')}"
            )
        if self._title_label:
            self._title_label.setText(p.get("title", ""))
        if self._email_val:
            self._email_val.setText(p.get("email", ""))
        if self._phone_val:
            self._phone_val.setText(p.get("phone", ""))
        if self._about_lbl:
            self._about_lbl.setText(p.get("about", ""))

        # Refrescar avatar si ahora existe una foto guardada
        if self._avatar_label:
            photo_path = resource_path(ASSETS.get("profile_photo", ""))
            if photo_path and os.path.exists(photo_path):
                px = QPixmap(photo_path)
                if not px.isNull():
                    size = self._avatar_size
                    self._avatar_label.setStyleSheet("")
                    self._avatar_label.setText("")
                    self._avatar_label.setPixmap(_round_pixmap(px, size))

    def _navigate(self, key):
        self.set_active(key)
        self.nav_changed.emit(key)

    def set_active(self, key):
        if self._current:
            btn = self._buttons.get(self._current)
            if btn:
                btn.setProperty("active", "false")
                btn.style().unpolish(btn)
                btn.style().polish(btn)
        self._current = key
        btn = self._buttons.get(key)
        if btn:
            btn.setProperty("active", "true")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
