from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QLineEdit, QComboBox,
    QMessageBox, QMenu
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer

from core.models import ProjectRepository, TaxonomyRepository
from ui.widgets.common import StatusBadge, VisibilityBadge, ChipLabel
from ui.icons import FAIcon, fa_pixmap
from utils.helpers import truncate_text, format_period


class ProjectsView(QWidget):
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

        # ── Top toolbar ──
        toolbar = QWidget()
        toolbar.setFixedHeight(64)
        toolbar.setStyleSheet("background: #0A0A0B; border-bottom: 1px solid #1E1E22;")
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(32, 0, 32, 0)
        tb_layout.setSpacing(12)

        heading = QLabel("Proyectos")
        heading.setObjectName("heading_label")
        tb_layout.addWidget(heading)
        tb_layout.addStretch()

        # Search icon + input
        search_w = QWidget()
        search_layout = QHBoxLayout(search_w)
        search_layout.setContentsMargins(0, 0, 0, 0)
        search_layout.setSpacing(6)
        search_icon = FAIcon(0xF002, size=13, color="#6B6B73")
        search_layout.addWidget(search_icon)
        self.search_input = QLineEdit()
        self.search_input.setObjectName("search_input")
        self.search_input.setPlaceholderText("Buscar proyectos...")
        self.search_input.setFixedWidth(260)
        self.search_input.textChanged.connect(lambda: self._search_timer.start(350))
        tb_layout.addWidget(search_w)

        self.cat_filter = QComboBox()
        self.cat_filter.addItem("Todas las categorías", "")
        for cat in TaxonomyRepository.get_categories():
            self.cat_filter.addItem(cat, cat)
        self.cat_filter.currentIndexChanged.connect(self._apply_filters)
        tb_layout.addWidget(self.cat_filter)

        self.status_filter = QComboBox()
        self.status_filter.addItem("Todos los estados", "")
        for s in ["En Progreso", "Completado", "Pausado", "Archivado"]:
            self.status_filter.addItem(s, s)
        self.status_filter.currentIndexChanged.connect(self._apply_filters)
        tb_layout.addWidget(self.status_filter)

        new_btn = QPushButton("+ Nuevo")
        new_btn.setObjectName("primary_btn")
        new_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        new_btn.clicked.connect(self.new_project.emit)
        tb_layout.addWidget(new_btn)

        layout.addWidget(toolbar)

        # ── Count label ──
        self.count_label = QLabel()
        self.count_label.setStyleSheet("font-family: \"Mononoki Nerd Font Mono\", \"Courier New\", monospace; color: #6B6B73; font-size: 12px; padding: 8px 32px 0;")
        layout.addWidget(self.count_label)

        # ── Scroll area ──
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.cards_container = QWidget()
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setContentsMargins(32, 12, 32, 32)
        self.cards_layout.setSpacing(10)

        scroll.setWidget(self.cards_container)
        layout.addWidget(scroll)

        self.refresh()

    def refresh(self):
        self._apply_filters()

    def _apply_filters(self):
        search = self.search_input.text().strip() or None
        category = self.cat_filter.currentData() or None
        status = self.status_filter.currentData() or None

        projects = ProjectRepository.get_all(
            search=search, category=category, status=status
        )

        # Clear cards
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        count = len(projects)
        self.count_label.setText(
            f"{count} proyecto{'s' if count != 1 else ''}"
            + (f" · filtrando" if search or category or status else "")
        )

        if not projects:
            self._show_empty()
            return

        for project in projects:
            card = self._make_card(project)
            self.cards_layout.addWidget(card)

        self.cards_layout.addStretch()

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
            msg_text = f"Sin resultados para \"{self.search_input.text()}\""
        msg = QLabel(msg_text)
        msg.setStyleSheet("font-size: 14px; color: #6B6B73; margin-top: 8px;")
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(msg)

        self.cards_layout.addWidget(w)
        self.cards_layout.addStretch()

    def _make_card(self, project):
        card = QWidget()
        card.setObjectName("project_card")
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        card.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        card.customContextMenuRequested.connect(
            lambda pos, p=project: self._show_context_menu(pos, p, card)
        )

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(8)

        # ── Top row ──
        top = QHBoxLayout()
        top.setSpacing(8)

        if project.featured:
            star = FAIcon(0xF005, size=11, color="#ED5D5C")
            star.setToolTip("Destacado")
            top.addWidget(star)

        title_lbl = QLabel(project.title)
        title_lbl.setStyleSheet("font-family: \"General Sans\"; font-size: 15px; font-weight: 600; color: #E7ECEF;")
        top.addWidget(title_lbl)
        top.addStretch()

        if project.category:
            cat_lbl = QLabel(project.category)
            cat_lbl.setStyleSheet("font-size: 11px; color: #3A3A42;")
            top.addWidget(cat_lbl)

            sep = QLabel("·")
            sep.setStyleSheet("color: #2A2A2E;")
            top.addWidget(sep)

        period = format_period(project.period_start, project.period_end)
        if period != "—":
            period_lbl = QLabel(period)
            period_lbl.setStyleSheet("font-size: 11px; color: #3A3A42;")
            top.addWidget(period_lbl)

        badge = StatusBadge(project.status)
        top.addWidget(badge)

        vis = VisibilityBadge(project.visibility)
        top.addWidget(vis)

        layout.addLayout(top)

        # ── Summary ──
        if project.summary:
            summary_lbl = QLabel(truncate_text(project.summary, 180))
            summary_lbl.setStyleSheet("font-size: 12px; color: #6B6B73; line-height: 1.5;")
            summary_lbl.setWordWrap(True)
            layout.addWidget(summary_lbl)

        # ── Tags ──
        tags_row = QHBoxLayout()
        tags_row.setSpacing(4)
        tags_row.setContentsMargins(0, 4, 0, 0)

        for tech in project.technologies[:5]:
            chip = ChipLabel(tech, variant="teal")
            tags_row.addWidget(chip)
        for skill in project.skills[:3]:
            chip = ChipLabel(skill, variant="coral")
            tags_row.addWidget(chip)
        for topic in project.topics[:2]:
            chip = ChipLabel(topic)
            tags_row.addWidget(chip)
        tags_row.addStretch()
        layout.addLayout(tags_row)

        # Click to open
        card.mousePressEvent = lambda e, pid=project.id: (
            self.open_project.emit(pid)
            if e.button() == Qt.MouseButton.LeftButton else None
        )

        return card

    def _show_context_menu(self, pos, project, card):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background: #1A1A1E;
                border: 1px solid #2A2A2E;
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                color: #E7ECEF;
                padding: 7px 16px;
                border-radius: 4px;
                font-size: 12px;
            }
            QMenu::item:selected { background: #2A2A2E; }
        """)

        edit_action = menu.addAction(fa_pixmap(0xF044, 14), "Editar proyecto")
        menu.addSeparator()
        delete_action = menu.addAction(fa_pixmap(0xF2ED, 14), "Eliminar proyecto")
        delete_action.setProperty("class", "danger")

        action = menu.exec(card.mapToGlobal(pos))
        if action == edit_action:
            self.open_project.emit(project.id)
        elif action == delete_action:
            reply = QMessageBox.question(
                self, "Confirmar eliminación",
                f"¿Eliminar el proyecto \"{project.title}\"?\nEsta acción no se puede deshacer.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                ProjectRepository.delete(project.id)
                self.refresh()
