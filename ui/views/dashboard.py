from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QLineEdit, QSizePolicy, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QAction
from core.models import ProjectRepository, EvidenceRepository
from ui.widgets.common import StatusBadge, ChipLabel
from ui.icons import FAIcon, fa_pixmap
from utils.helpers import format_period


class DashboardView(QWidget):
    open_project = pyqtSignal(int)
    new_project = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._search_timer = QTimer()
        self._search_timer.setSingleShot(True)
        self._search_timer.timeout.connect(self._apply_filters)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Toolbar
        toolbar = QWidget()
        toolbar.setObjectName("toolbar_dash")
        toolbar.setFixedHeight(64)
        toolbar.setStyleSheet("#toolbar_dash { background: #0A0A0B; border-bottom: 1px solid #1A1A1E; }")
        tb = QHBoxLayout(toolbar)
        tb.setContentsMargins(32, 0, 32, 0)
        tb.setSpacing(12)

        title = QLabel("Proyectos")
        title.setObjectName("heading_label")
        tb.addWidget(title)
        tb.addStretch()

        # Search input with leading icon
        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_input")
        self.search_input.setPlaceholderText(" Buscar proyectos...")
        self.search_input.setFixedWidth(260)
        self.search_input.textChanged.connect(lambda: self._search_timer.start(350))
        search_action = QAction(self.search_input)
        search_action.setIcon(fa_pixmap(0xF002, 14, "#6B6B73"))
        self.search_input.addAction(search_action, QLineEdit.ActionPosition.LeadingPosition)
        tb.addWidget(self.search_input)

        new_btn = QPushButton("+ Nuevo Proyecto")
        new_btn.setObjectName("primary_btn")
        new_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        new_btn.clicked.connect(self.new_project.emit)
        new_btn.setFixedHeight(36)
        tb.addWidget(new_btn)

        layout.addWidget(toolbar)

        # Count label
        self.count_label = QLabel()
        self.count_label.setStyleSheet("font-family: \"Mononoki Nerd Font Mono\", \"Courier New\", monospace; color: #6B6B73; font-size: 12px; padding: 8px 32px 0;")
        layout.addWidget(self.count_label)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        self._grid_layout = QVBoxLayout(container)
        self._grid_layout.setContentsMargins(32, 12, 32, 32)
        self._grid_layout.setSpacing(12)

        scroll.setWidget(container)
        layout.addWidget(scroll)

        self.refresh()

    def refresh(self):
        self._apply_filters()

    def _apply_filters(self):
        search = self.search_input.text().strip() or None

        projects = ProjectRepository.get_all(search=search)

        while self._grid_layout.count():
            item = self._grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        count = len(projects)
        self.count_label.setText(
            f"{count} proyecto{'s' if count != 1 else ''}"
            + (f" \u00B7 filtrando" if search else "")
        )

        if not projects:
            self._show_empty()
            return

        # Grid: 2 columns
        row_w = None
        row_layout = None
        for i, project in enumerate(projects):
            if i % 2 == 0:
                row_w = QWidget()
                row_layout = QHBoxLayout(row_w)
                row_layout.setContentsMargins(0, 0, 0, 0)
                row_layout.setSpacing(12)
                self._grid_layout.addWidget(row_w)

            card = self._make_card(project)
            row_layout.addWidget(card)

        self._grid_layout.addStretch()

    def _show_empty(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setContentsMargins(40, 60, 40, 60)

        icon = FAIcon(0xF1B2, size=36, color="#2A2A2E")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(icon)

        msg_text = "No se encontraron proyectos"
        if self.search_input.text():
            msg_text = f'Sin resultados para "{self.search_input.text()}"'
        msg = QLabel(msg_text)
        msg.setStyleSheet("font-size: 14px; color: #6B6B73; margin-top: 8px;")
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(msg)

        sub = QLabel("Crea tu primer proyecto para comenzar")
        sub.setStyleSheet("font-size: 12px; color: #3A3A42;")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(sub)

        btn = QPushButton("Crear primer proyecto")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedWidth(220)
        btn.setFixedHeight(36)
        btn.clicked.connect(self.new_project.emit)
        lay.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self._grid_layout.addWidget(w)
        self._grid_layout.addStretch()

    def _make_card(self, project):
        card = QWidget()
        card.setObjectName("project_card_featured" if project.featured else "project_card")
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        card.setMinimumHeight(180)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(6)

        # Top row: category (left) | star + status (right)
        top = QHBoxLayout()
        top.setSpacing(6)

        if project.category:
            cat = QLabel(project.category)
            cat.setStyleSheet("font-size: 10px; font-weight: 600; color: #4AAEB0; letter-spacing: 0.5px;")
            top.addWidget(cat)
        else:
            placeholder = QLabel()
            top.addWidget(placeholder)

        top.addStretch()

        if project.featured:
            star = FAIcon(0xF005, size=11, color="#ED5D5C")
            top.addWidget(star)

        badge = StatusBadge(project.status)
        top.addWidget(badge)

        layout.addLayout(top)

        # Title
        title = QLabel(project.title)
        title.setStyleSheet("font-family: \"General Sans\"; font-size: 15px; font-weight: 700; color: #FFFFFF;")
        title.setWordWrap(True)
        layout.addWidget(title)

        # Summary (full text, sin truncar)
        if project.summary:
            summary = QLabel(project.summary)
            summary.setStyleSheet("font-size: 12px; color: #8B8B93; line-height: 1.5;")
            summary.setWordWrap(True)
            layout.addWidget(summary)

        # Technology tags
        if project.technologies:
            tags_row = QHBoxLayout()
            tags_row.setSpacing(4)
            tags_row.setContentsMargins(0, 2, 0, 0)
            for tech in project.technologies[:4]:
                chip = ChipLabel(tech, variant="teal")
                tags_row.addWidget(chip)
            tags_row.addStretch()
            layout.addLayout(tags_row)

        layout.addStretch()

        # Bottom: separator + date + evidence count
        sep = QFrame()
        sep.setObjectName("hairline")
        layout.addWidget(sep)

        bottom = QHBoxLayout()
        bottom.setSpacing(8)

        period = format_period(project.period_start, project.period_end)
        date_lbl = QLabel(period)
        date_lbl.setStyleSheet("font-size: 10px; color: #3A3A42;")
        bottom.addWidget(date_lbl)

        bottom.addStretch()

        ev_count = EvidenceRepository.count_by_project(project.id)
        ev_lbl = QLabel(f"{ev_count} evidencia{'s' if ev_count != 1 else ''}")
        ev_lbl.setStyleSheet("font-size: 10px; color: #3A3A42;")
        bottom.addWidget(ev_lbl)

        delete_btn = QPushButton()
        delete_btn.setIcon(fa_pixmap(0xF2ED, 12, "#ED5D5C"))
        delete_btn.setFixedSize(24, 24)
        delete_btn.setObjectName("icon_btn")
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setToolTip("Eliminar proyecto")
        delete_btn.clicked.connect(
            lambda checked, pid=project.id, t=project.title: self._delete_project(pid, t)
        )
        bottom.addWidget(delete_btn)

        layout.addLayout(bottom)

        # Click handler
        card.mousePressEvent = lambda e, pid=project.id: (
            self.open_project.emit(pid)
            if e.button() == Qt.MouseButton.LeftButton else None
        )

        return card

    def _delete_project(self, project_id, title):
        reply = QMessageBox.question(
            self, "Confirmar eliminación",
            f"¿Eliminar el proyecto \"{title}\"?\nEsta acción no se puede deshacer.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            ProjectRepository.delete(project_id)
            self.refresh()
