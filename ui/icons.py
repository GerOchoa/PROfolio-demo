from PyQt6.QtWidgets import QLabel, QHBoxLayout, QWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap, QPainter, QColor, QIcon

FA_SOLID = "Font Awesome 7 Free Solid"
FA_REGULAR = "Font Awesome 7 Free"


class FAIcon(QLabel):
    def __init__(self, codepoint, size=14, color=None, parent=None):
        super().__init__(chr(codepoint), parent)
        css = f"font-family: \"{FA_SOLID}\"; font-size: {size}px;"
        if color:
            css += f" color: {color};"
        self.setStyleSheet(css)


def fa_pixmap(codepoint, size=16, color="#E7ECEF"):
    px = QPixmap(size, size)
    px.fill(Qt.GlobalColor.transparent)
    painter = QPainter(px)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    font = QFont(FA_SOLID, int(size * 0.7))
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(0, 0, size, size, Qt.AlignmentFlag.AlignCenter, chr(codepoint))
    painter.end()
    return QIcon(px)


def fa_button(text, codepoint, object_name=None):
    btn = QWidget()
    layout = QHBoxLayout(btn)
    layout.setContentsMargins(8, 6, 12, 6)
    layout.setSpacing(6)
    icon = FAIcon(codepoint, size=12, color="#6B6B73")
    layout.addWidget(icon)
    label = QLabel(text)
    label.setStyleSheet("color: #6B6B73; font-size: 13px; font-weight: 500;")
    layout.addWidget(label)
    layout.addStretch()
    if object_name:
        btn.setObjectName(object_name)
    return btn
