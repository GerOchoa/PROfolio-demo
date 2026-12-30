from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QListWidget, QListWidgetItem,
    QInputDialog, QMessageBox, QTabWidget
)
from PyQt6.QtCore import Qt

from core.models import TaxonomyRepository
from core.database import get_connection
from ui.widgets.common import SectionHeader


class TaxonomyView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QWidget()
        header.setFixedHeight(64)
        header.setStyleSheet("background: #0A0A0B; border-bottom: 1px solid #1E1E22;")
        h = QHBoxLayout(header)
        h.setContentsMargins(32, 0, 32, 0)

        title = QLabel("Etiquetas")
        title.setObjectName("heading_label")
        h.addWidget(title)
        h.addStretch()

        hint = QLabel("Gestiona los tags disponibles en toda la aplicación")
        hint.setStyleSheet("font-size: 12px; color: #4A4A52;")
        h.addWidget(hint)

        layout.addWidget(header)

        # Tabs
        tabs = QTabWidget()
        tabs.setDocumentMode(True)

        tabs.addTab(self._build_section("topic", "Temas"), "Temas")
        tabs.addTab(self._build_section("skill", "Habilidades"), "Habilidades")
        tabs.addTab(self._build_section("technology", "Tecnologías"), "Tecnologías")
        tabs.addTab(self._build_categories_section(), "Categorías")

        layout.addWidget(tabs)

    def _build_section(self, tag_type, label):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(32, 20, 32, 20)
        layout.setSpacing(16)

        desc_map = {
            "topic": "Representan dominios funcionales o conceptuales (máx. recomendado: 5 por proyecto).",
            "skill": "Representan capacidades demostradas (máx. recomendado: 5 por proyecto).",
            "technology": "Representan herramientas o plataformas utilizadas (máx. recomendado: 8 por proyecto).",
        }
        desc = QLabel(desc_map.get(tag_type, ""))
        desc.setStyleSheet("font-size: 12px; color: #4A4A52;")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        # Toolbar
        tb = QHBoxLayout()
        add_btn = QPushButton(f"+ Agregar {label[:-1] if label.endswith('s') else label}")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        list_widget = QListWidget()
        list_widget.setStyleSheet("""
            QListWidget {
                background: #141418;
                border: 1px solid #1E1E22;
                border-radius: 8px;
                padding: 4px;
            }
            QListWidget::item {
                color: #D9D9DD;
                padding: 8px 12px;
                border-radius: 6px;
                font-size: 13px;
            }
            QListWidget::item:selected { background: #1E1E22; }
            QListWidget::item:hover { background: #1A1A1E; }
        """)

        TABLE_MAP = {
            "topic": "project_topics",
            "skill": "project_skills",
            "technology": "project_technologies",
        }

        def reload():
            list_widget.clear()
            tags = TaxonomyRepository.get_all(tag_type)
            table = TABLE_MAP.get(tag_type)
            for tag in tags:
                conn = get_connection()
                row = conn.execute(
                    f"SELECT COUNT(*) as cnt FROM {table} WHERE name = ?", (tag,)
                ).fetchone()
                conn.close()
                cnt = row["cnt"] if row else 0
                item = QListWidgetItem(f"{tag}   ({cnt} uso{'s' if cnt != 1 else ''})")
                item.setData(Qt.ItemDataRole.UserRole, tag)
                list_widget.addItem(item)

        def add_tag():
            text, ok = QInputDialog.getText(
                widget, f"Nuevo {label[:-1] if label.endswith('s') else label}",
                "Nombre:"
            )
            if ok and text.strip():
                TaxonomyRepository.add(tag_type, text.strip())
                reload()

        add_btn.clicked.connect(add_tag)

        del_btn = QPushButton("Eliminar seleccionado")
        del_btn.setObjectName("danger_btn")
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        def delete_tag():
            item = list_widget.currentItem()
            if not item:
                return
            tag_name = item.data(Qt.ItemDataRole.UserRole)
            reply = QMessageBox.question(
                widget, "Eliminar tag",
                f"¿Eliminar \"{tag_name}\" del catálogo?\n"
                "Los proyectos que ya usan este tag no se modifican.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                conn = get_connection()
                conn.execute(
                    "DELETE FROM taxonomy_tags WHERE type = ? AND name = ?",
                    (tag_type, tag_name)
                )
                conn.commit()
                conn.close()
                reload()

        del_btn.clicked.connect(delete_tag)

        tb.addWidget(add_btn)
        tb.addStretch()
        tb.addWidget(del_btn)
        layout.addLayout(tb)
        layout.addWidget(list_widget)

        reload()
        return widget

    def _build_categories_section(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(32, 20, 32, 20)
        layout.setSpacing(16)

        desc = QLabel("Cada proyecto pertenece a una categoría principal que define su dominio.")
        desc.setStyleSheet("font-size: 12px; color: #4A4A52;")
        layout.addWidget(desc)

        tb = QHBoxLayout()
        add_btn = QPushButton("+ Agregar Categoría")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        list_widget = QListWidget()
        list_widget.setStyleSheet("""
            QListWidget {
                background: #141418;
                border: 1px solid #1E1E22;
                border-radius: 8px;
                padding: 4px;
            }
            QListWidget::item {
                color: #D9D9DD;
                padding: 8px 12px;
                border-radius: 6px;
                font-size: 13px;
            }
            QListWidget::item:selected { background: #1E1E22; }
            QListWidget::item:hover { background: #1A1A1E; }
        """)

        def reload():
            list_widget.clear()
            for cat in TaxonomyRepository.get_categories():
                conn = get_connection()
                row = conn.execute(
                    "SELECT COUNT(*) as cnt FROM projects WHERE category = ?", (cat,)
                ).fetchone()
                conn.close()
                cnt = row["cnt"] if row else 0
                item = QListWidgetItem(f"{cat}   ({cnt} proyecto{'s' if cnt != 1 else ''})")
                item.setData(Qt.ItemDataRole.UserRole, cat)
                list_widget.addItem(item)

        def add_cat():
            text, ok = QInputDialog.getText(widget, "Nueva Categoría", "Nombre:")
            if ok and text.strip():
                TaxonomyRepository.add_category(text.strip())
                reload()

        add_btn.clicked.connect(add_cat)

        del_btn = QPushButton("Eliminar seleccionado")
        del_btn.setObjectName("danger_btn")
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        def delete_cat():
            item = list_widget.currentItem()
            if not item:
                return
            cat_name = item.data(Qt.ItemDataRole.UserRole)
            reply = QMessageBox.question(
                widget, "Eliminar categoría",
                f"¿Eliminar \"{cat_name}\" del catálogo?\n"
                "Los proyectos que ya usan esta categoría no se modifican.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                TaxonomyRepository.delete_category(cat_name)
                reload()

        del_btn.clicked.connect(delete_cat)

        tb.addWidget(add_btn)
        tb.addStretch()
        tb.addWidget(del_btn)
        layout.addLayout(tb)
        layout.addWidget(list_widget)

        reload()
        return widget
