from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal

from core.models import StoryRepository
from ui.dialogs.story_form import StoryFormDialog
from ui.icons import FAIcon, fa_pixmap
from ui.widgets.common import FlowLayout, StatusBadge
from utils.helpers import truncate_text

STEP_WIDTH = 190
STEP_HEIGHT = 124


class StoriesView(QWidget):
    """Agrupa proyectos en historias: secuencias de pasos unidos por flechas."""
    open_project = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        toolbar = QWidget()
        toolbar.setObjectName("toolbar_stories")
        toolbar.setFixedHeight(64)
        toolbar.setStyleSheet("#toolbar_stories { background: #0A0A0B; border-bottom: 1px solid #1A1A1E; }")
        tb = QHBoxLayout(toolbar)
        tb.setContentsMargins(32, 0, 32, 0)

        title = QLabel("Historias")
        title.setObjectName("heading_label")
        tb.addWidget(title)
        tb.addStretch()

        new_btn = QPushButton("+ Nueva Historia")
        new_btn.setObjectName("primary_btn")
        new_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        new_btn.setFixedHeight(36)
        new_btn.clicked.connect(lambda: self._edit_story(None))
        tb.addWidget(new_btn)
        layout.addWidget(toolbar)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        self._list_layout = QVBoxLayout(container)
        self._list_layout.setContentsMargins(32, 20, 32, 32)
        self._list_layout.setSpacing(16)
        scroll.setWidget(container)
        layout.addWidget(scroll)

        self.refresh()

    def refresh(self):
        while self._list_layout.count():
            item = self._list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        stories = StoryRepository.get_all()
        for story in stories:
            self._list_layout.addWidget(self._make_story(story))
        if not stories:
            empty = QLabel("Todavía no hay historias.\nCrea una para agrupar proyectos en una secuencia.")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet("font-size: 14px; color: #6B6B73; padding: 60px;")
            self._list_layout.addWidget(empty)
        self._list_layout.addStretch()

    def _make_story(self, story):
        # Un QFrame sin padding QSS: #detail_card lo suma a los márgenes del layout
        block = QFrame()
        block.setObjectName("project_card")
        layout = QVBoxLayout(block)
        layout.setContentsMargins(20, 14, 20, 18)
        layout.setSpacing(8)

        head = QHBoxLayout()
        title = QLabel(story["title"])
        title.setWordWrap(True)
        title.setStyleSheet("font-family: \"General Sans\"; font-size: 17px; font-weight: 700; color: #FFFFFF;")
        head.addWidget(title, 1)
        head.addWidget(self._icon_button(
            0xF044, "#8B8B93", "Editar historia", lambda: self._edit_story(story)))
        head.addWidget(self._icon_button(
            0xF2ED, "#ED5D5C", "Eliminar historia", lambda: self._delete_story(story)))
        layout.addLayout(head)

        if story["description"]:
            desc = QLabel(story["description"])
            desc.setWordWrap(True)
            desc.setStyleSheet("font-size: 12px; color: #8B8B93;")
            layout.addWidget(desc)

        flow_w = QWidget()
        flow_w.setStyleSheet("background: transparent;")
        flow = FlowLayout(flow_w)
        flow.setContentsMargins(0, 0, 0, 0)
        flow.setSpacing(8)
        for i, step in enumerate(story["steps"]):
            flow.addWidget(self._make_step(story, step, with_arrow=i > 0))
        layout.addWidget(flow_w)
        return block

    def _make_step(self, story, step, with_arrow):
        # La flecha viaja con su paso para que no quede suelta al cambiar de renglón
        cell = QWidget()
        cell.setStyleSheet("background: transparent;")
        row = QHBoxLayout(cell)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(8)
        if with_arrow:
            row.addWidget(FAIcon(0xF061, size=14, color="#ED5D5C"))

        linked = step["project_id"] is not None
        card = QFrame()
        card.setObjectName("story_step" if linked else "story_step_empty")
        card.setFixedSize(STEP_WIDTH, STEP_HEIGHT)
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(4)

        label = QLabel(truncate_text(step["label"], 40))
        label.setWordWrap(True)
        label.setStyleSheet(
            "font-family: \"General Sans\"; font-size: 14px; font-weight: 700; "
            f"color: {'#FFFFFF' if linked else '#8B8B93'};"
        )
        lay.addWidget(label)

        if linked:
            project = QLabel(truncate_text(step["project_title"], 55))
            project.setWordWrap(True)
            project.setStyleSheet("font-size: 11px; color: #8B8B93;")
            lay.addWidget(project)
            lay.addStretch()
            lay.addWidget(StatusBadge(step["project_status"]), alignment=Qt.AlignmentFlag.AlignLeft)
            card.setToolTip(f"{step['label']}\n{step['project_title']}")
            action = lambda: self.open_project.emit(step["project_id"])
        else:
            lay.addStretch()
            hint = QLabel("Vincular tarjeta")
            hint.setStyleSheet("font-size: 11px; color: #4AAEB0;")
            lay.addWidget(hint)
            card.setToolTip(f"{step['label']}\nEste paso no tiene un proyecto vinculado")
            action = lambda: self._edit_story(story)

        card.mousePressEvent = lambda e: (
            action() if e.button() == Qt.MouseButton.LeftButton else None
        )
        row.addWidget(card)
        return cell

    def _icon_button(self, codepoint, color, tooltip, callback):
        btn = QPushButton()
        btn.setIcon(fa_pixmap(codepoint, 14, color))
        btn.setObjectName("icon_btn")
        btn.setFixedSize(26, 26)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setToolTip(tooltip)
        btn.clicked.connect(lambda checked: callback())
        return btn

    def _edit_story(self, story):
        dlg = StoryFormDialog(story, parent=self)
        if dlg.exec():
            self.refresh()

    def _delete_story(self, story):
        reply = QMessageBox.question(
            self, "Confirmar eliminación",
            f"¿Eliminar la historia \"{story['title']}\"?\nLos proyectos vinculados no se borran.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            StoryRepository.delete(story["id"])
            self.refresh()
