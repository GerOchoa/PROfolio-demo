from PyQt6.QtWidgets import (
    QWidget, QLabel, QHBoxLayout, QVBoxLayout, QPushButton,
    QFrame, QLineEdit, QCompleter, QSizePolicy, QScrollArea,
    QLayout
)
from PyQt6.QtCore import Qt, pyqtSignal, QStringListModel, QRect, QSize, QPoint
from utils.helpers import STATUS_COLORS, VISIBILITY_COLORS


class ChipLabel(QLabel):
    """Small rounded tag chip."""
    def __init__(self, text, variant="default", removable=False, parent=None):
        super().__init__(parent)
        self.setText(text)
        self.setObjectName(
            "tag_chip_coral" if variant == "coral"
            else "tag_chip_teal" if variant == "teal"
            else "tag_chip"
        )
        self.setCursor(Qt.CursorShape.ArrowCursor)


class RemovableChip(QWidget):
    """Chip with an × remove button."""
    removed = pyqtSignal(str)

    def __init__(self, text, variant="default", parent=None):
        super().__init__(parent)
        self._text = text
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 3, 4, 3)
        layout.setSpacing(4)

        self.label = QLabel(text)
        self.label.setStyleSheet("font-size: 11px; font-weight: 500; color: #D9D9DD;")
        layout.addWidget(self.label)

        remove_btn = QPushButton("×")
        remove_btn.setFixedSize(14, 14)
        remove_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #6B6B73;
                border: none;
                font-size: 13px;
                font-weight: 700;
                padding: 0;
            }
            QPushButton:hover { color: #ED5D5C; }
        """)
        remove_btn.clicked.connect(lambda: self.removed.emit(self._text))
        layout.addWidget(remove_btn)

        color_map = {
            "coral": ("#2A1515", "#3A2020"),
            "teal": ("#0A1E1E", "#0F3030"),
            "default": ("#1E1E22", "#2A2A2E"),
        }
        bg, border = color_map.get(variant, color_map["default"])
        self.setStyleSheet(f"""
            RemovableChip {{
                background: {bg};
                border: 1px solid {border};
                border-radius: 20px;
            }}
        """)

    def get_text(self):
        return self._text


class TagEditor(QWidget):
    """
    A tag editor that shows existing tags as removable chips
    and allows adding new ones via an autocomplete line edit.
    """
    tags_changed = pyqtSignal(list)

    def __init__(self, placeholder="Agregar...", suggestions=None, variant="default",
                 max_tags=None, parent=None):
        super().__init__(parent)
        self._variant = variant
        self._max_tags = max_tags
        self._tags = []
        self._suggestions = suggestions or []

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(6)

        # Chips container (wrapping)
        self.chips_widget = QWidget()
        self.chips_layout = FlowLayout(self.chips_widget)
        self.chips_layout.setContentsMargins(0, 0, 0, 0)
        self.chips_layout.setSpacing(4)
        outer.addWidget(self.chips_widget)

        # Input
        self.input = QLineEdit()
        self.input.setPlaceholderText(placeholder)
        self.input.setObjectName("search_input")
        self.input.setFixedHeight(32)
        self.input.returnPressed.connect(self._add_from_input)

        if self._suggestions:
            completer = QCompleter(self._suggestions)
            completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
            completer.setFilterMode(Qt.MatchFlag.MatchContains)
            completer.activated.connect(self._add_tag_str)
            self.input.setCompleter(completer)

        outer.addWidget(self.input)

    def _add_from_input(self):
        text = self.input.text().strip()
        if text:
            self._add_tag_str(text)

    def _add_tag_str(self, text):
        text = text.strip()
        if not text or text in self._tags:
            self.input.clear()
            return
        if self._max_tags and len(self._tags) >= self._max_tags:
            self.input.clear()
            return
        self._tags.append(text)
        self._rebuild_chips()
        self.input.clear()
        self.tags_changed.emit(self._tags)

    def _rebuild_chips(self):
        while self.chips_layout.count():
            item = self.chips_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for tag in self._tags:
            chip = RemovableChip(tag, variant=self._variant)
            chip.removed.connect(self._remove_tag)
            self.chips_layout.addWidget(chip)

    def _remove_tag(self, text):
        if text in self._tags:
            self._tags.remove(text)
        self._rebuild_chips()
        self.tags_changed.emit(self._tags)

    def set_tags(self, tags):
        self._tags = list(tags)
        self._rebuild_chips()

    def get_tags(self):
        return list(self._tags)

    def update_suggestions(self, suggestions):
        self._suggestions = suggestions
        if self.input.completer():
            model = QStringListModel(suggestions)
            self.input.completer().setModel(model)


class FlowLayout(QLayout):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._items = []
        self._h_spacing = 4
        self._v_spacing = 4

    def setSpacing(self, s):
        self._h_spacing = s
        self._v_spacing = s

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        if 0 <= index < len(self._items):
            return self._items[index]
        return None

    def takeAt(self, index):
        if 0 <= index < len(self._items):
            return self._items.pop(index)
        return None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._do_layout(QRect(0, 0, width, 0), test_only=True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._do_layout(rect, test_only=False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        m = self.contentsMargins()
        size += QSize(m.left() + m.right(), m.top() + m.bottom())
        return size

    def _do_layout(self, rect, test_only):
        m = self.contentsMargins()
        eff = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        x, y = eff.x(), eff.y()
        line_height = 0

        for item in self._items:
            w = item.widget()
            space_x = self._h_spacing
            space_y = self._v_spacing
            next_x = x + item.sizeHint().width() + space_x
            if next_x - space_x > eff.right() and line_height > 0:
                x = eff.x()
                y += line_height + space_y
                next_x = x + item.sizeHint().width() + space_x
                line_height = 0
            if not test_only:
                item.setGeometry(QRect(QPoint(x, y), item.sizeHint()))
            x = next_x
            line_height = max(line_height, item.sizeHint().height())

        return y + line_height - rect.y() + m.bottom()


class StatusBadge(QLabel):
    def __init__(self, status, parent=None):
        super().__init__(status, parent)
        color = STATUS_COLORS.get(status, "#6B6B73")
        self.setObjectName("status_badge")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet(f"""
            QLabel {{
                background-color: {color}22;
                color: {color};
                border: 1px solid {color}55;
                border-radius: 12px;
                padding: 2px 10px;
                font-size: 11px;
                font-weight: 600;
            }}
        """)


class VisibilityBadge(QLabel):
    def __init__(self, visibility, parent=None):
        super().__init__(visibility, parent)
        color = VISIBILITY_COLORS.get(visibility, "#6B6B73")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet(f"""
            QLabel {{
                background-color: {color}22;
                color: {color};
                border: 1px solid {color}44;
                border-radius: 10px;
                padding: 2px 8px;
                font-size: 10px;
                font-weight: 600;
            }}
        """)


class KPICard(QWidget):
    def __init__(self, value, label, accent_color="#ED5D5C", parent=None):
        super().__init__(parent)
        self.setObjectName("kpi_card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(4)

        val_label = QLabel(str(value))
        val_label.setObjectName("kpi_value")
        val_label.setStyleSheet(f"font-size: 32px; font-weight: 700; color: {accent_color}; letter-spacing: -1px;")
        val_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(val_label)

        lbl = QLabel(label.upper())
        lbl.setObjectName("kpi_label")
        lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(lbl)


class SectionHeader(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text.upper(), parent)
        self.setObjectName("section_label")


class HSeparator(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.HLine)
        self.setStyleSheet("background: #1E1E22; border: none; max-height: 1px;")


class FormRow(QWidget):
    """Label + widget pair for form layouts."""
    def __init__(self, label_text, widget, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        lbl = QLabel(label_text)
        lbl.setStyleSheet("font-size: 11px; font-weight: 600; color: #6B6B73; letter-spacing: 0.5px;")
        layout.addWidget(lbl)
        layout.addWidget(widget)
