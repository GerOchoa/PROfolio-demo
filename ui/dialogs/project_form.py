from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTextEdit, QComboBox, QCheckBox, QTabWidget,
    QWidget, QScrollArea, QFrame, QMessageBox,
    QListWidget, QListWidgetItem, QInputDialog
)
from PyQt6.QtCore import Qt, pyqtSignal

from core.models import Project, ProjectRepository, TaxonomyRepository, EvidenceRepository, LessonRepository
from ui.widgets.common import TagEditor, FormRow, SectionHeader, HSeparator
from ui.icons import fa_pixmap, FAIcon


class ProjectFormDialog(QDialog):
    saved = pyqtSignal(int)

    def __init__(self, project_id=None, parent=None):
        super().__init__(parent)
        self._project_id = project_id
        self._project = None
        self.setWindowTitle("Proyecto" if not project_id else "Editar Proyecto")
        self.setMinimumSize(860, 700)
        self.resize(980, 760)
        self.setStyleSheet("""
            QDialog { background: #0F0F10; }
        """)
        self._build_ui()
        if project_id:
            self._load_project()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # ── Header bar ──
        header_w = QWidget()
        header_w.setObjectName("toolbar_form")
        header_w.setFixedHeight(56)
        header_w.setStyleSheet("#toolbar_form { background: #0A0A0B; border-bottom: 1px solid #1E1E22; }")
        h_layout = QHBoxLayout(header_w)
        h_layout.setContentsMargins(24, 0, 24, 0)

        self.dialog_title = QLabel("Nuevo Proyecto")
        self.dialog_title.setStyleSheet("font-family: \"General Sans\"; font-size: 15px; font-weight: 700; color: #E7ECEF;")
        h_layout.addWidget(self.dialog_title)
        h_layout.addStretch()

        cancel_btn = QPushButton("Cancelar")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        h_layout.addWidget(cancel_btn)

        self.save_btn = QPushButton("Guardar")
        self.save_btn.setObjectName("default_btn")
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.clicked.connect(self._save)
        h_layout.addWidget(self.save_btn)

        outer.addWidget(header_w)

        # ── Tab widget ──
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        outer.addWidget(self.tabs)

        self.tabs.addTab(self._build_general_tab(), "General")
        self.tabs.addTab(self._build_narrative_tab(), "Narrativa")
        self.tabs.addTab(self._build_taxonomy_tab(), "Taxonomía")
        self.tabs.addTab(self._build_evidence_tab(), "Evidencias")
        self.tabs.addTab(self._build_lessons_tab(), "Lecciones")

    # ─── General Tab ─────────────────────────────────────
    def _build_general_tab(self):
        tab = QScrollArea()
        tab.setWidgetResizable(True)
        tab.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(16)
        tab.setWidget(content)

        # Title
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Nombre del proyecto...")
        self.title_input.setStyleSheet("font-size: 16px; font-weight: 600;")
        layout.addWidget(FormRow("TÍTULO *", self.title_input))

        # Row: Category + Status
        row1 = QHBoxLayout()
        row1.setSpacing(16)

        categories = TaxonomyRepository.get_categories()
        self.category_combo = QComboBox()
        self.category_combo.addItem("— Sin categoría —", "")
        for cat in categories:
            self.category_combo.addItem(cat, cat)
        row1.addWidget(FormRow("CATEGORÍA", self.category_combo), 1)

        self.status_combo = QComboBox()
        for s in ["En Progreso", "Completado", "Pausado", "Archivado"]:
            self.status_combo.addItem(s, s)
        row1.addWidget(FormRow("ESTADO", self.status_combo), 1)

        row1.addStretch(1)
        layout.addLayout(row1)

        # Period
        row2 = QHBoxLayout()
        row2.setSpacing(16)
        self.period_start = QLineEdit()
        self.period_start.setPlaceholderText("ej. Ene 2023")
        row2.addWidget(FormRow("INICIO", self.period_start), 1)

        self.period_end = QLineEdit()
        self.period_end.setPlaceholderText("ej. Mar 2023  /  Actualidad")
        row2.addWidget(FormRow("FIN", self.period_end), 1)

        row2.addStretch(1)
        layout.addLayout(row2)

        # Featured checkbox
        self.featured_check = QCheckBox("Marcar como proyecto destacado")
        layout.addWidget(self.featured_check)

        layout.addStretch()
        return tab

    # ─── Narrative Tab ────────────────────────────────────
    def _build_narrative_tab(self):
        tab = QScrollArea()
        tab.setWidgetResizable(True)
        tab.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)
        tab.setWidget(content)

        hint = QLabel(
            "Documenta el contexto y valor del proyecto. "
            "Esta narrativa se usará para generar CVs y portfolios."
        )
        hint.setStyleSheet("font-size: 12px; color: #4A4A52; background: #141418; "
                           "border: 1px solid #1E1E22; border-radius: 8px; padding: 10px 14px;")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        self.need_input = QTextEdit()
        self.need_input.setPlaceholderText(
            "¿Cuál era el problema o necesidad que originó este proyecto? "
            "¿Qué dolor, ineficiencia o brecha existía?"
        )
        self.need_input.setFixedHeight(110)
        layout.addWidget(FormRow("NECESIDAD / CONTEXTO", self.need_input))

        self.summary_input = QTextEdit()
        self.summary_input.setPlaceholderText(
            "Descripción concisa del proyecto. ¿De qué se trató? ¿Cuál fue tu rol?"
        )
        self.summary_input.setFixedHeight(110)
        layout.addWidget(FormRow("RESUMEN", self.summary_input))

        self.solution_input = QTextEdit()
        self.solution_input.setPlaceholderText(
            "¿Qué solución diseñaste o implementaste? ¿Qué decisiones técnicas tomaste?"
        )
        self.solution_input.setFixedHeight(110)
        layout.addWidget(FormRow("SOLUCIÓN", self.solution_input))

        self.result_input = QTextEdit()
        self.result_input.setPlaceholderText(
            "¿Cuál fue el impacto? Incluye métricas si es posible: % mejora, tiempo ahorrado, costo reducido..."
        )
        self.result_input.setFixedHeight(110)
        layout.addWidget(FormRow("RESULTADO / IMPACTO", self.result_input))

        self.observations_input = QTextEdit()
        self.observations_input.setPlaceholderText("Notas adicionales, contexto interno, advertencias...")
        self.observations_input.setFixedHeight(80)
        layout.addWidget(FormRow("OBSERVACIONES", self.observations_input))

        layout.addStretch()
        return tab

    # ─── Taxonomy Tab ─────────────────────────────────────
    def _build_taxonomy_tab(self):
        tab = QScrollArea()
        tab.setWidgetResizable(True)
        tab.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(20)
        tab.setWidget(content)

        hint = QLabel("Clasifica el proyecto para construir tu mapa de habilidades y tecnologías.")
        hint.setStyleSheet("font-size: 12px; color: #4A4A52; background: #141418; "
                           "border: 1px solid #1E1E22; border-radius: 8px; padding: 10px 14px;")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        topics = TaxonomyRepository.get_all("topic")
        self.topics_editor = TagEditor(
            placeholder="Agregar tema...", suggestions=topics,
            variant="default", max_tags=5
        )
        layout.addWidget(FormRow("TEMAS  (máx. 5)", self.topics_editor))

        skills = TaxonomyRepository.get_all("skill")
        self.skills_editor = TagEditor(
            placeholder="Agregar habilidad...", suggestions=skills,
            variant="coral", max_tags=5
        )
        layout.addWidget(FormRow("HABILIDADES  (máx. 5)", self.skills_editor))

        techs = TaxonomyRepository.get_all("technology")
        self.techs_editor = TagEditor(
            placeholder="Agregar tecnología...", suggestions=techs,
            variant="teal", max_tags=8
        )
        layout.addWidget(FormRow("TECNOLOGÍAS  (máx. 8)", self.techs_editor))

        layout.addStretch()
        return tab

    # ─── Evidence Tab ─────────────────────────────────────
    def _build_evidence_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(16)

        if not self._project_id:
            note = QLabel("Guarda el proyecto primero para agregar evidencias.")
            note.setStyleSheet("color: #6B6B73; font-size: 13px;")
            layout.addWidget(note)
            layout.addStretch()
            return tab

        # Button row
        btn_row = QHBoxLayout()
        add_btn = QPushButton("+ Agregar Evidencia")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(self._add_evidence)
        btn_row.addWidget(add_btn)
        btn_row.addStretch()
        self.evidence_delete_btn = QPushButton("Eliminar")
        self.evidence_delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.evidence_delete_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #ED5D5C;
                border: 1px solid #ED5D5C;
                border-radius: 8px;
                padding: 7px 16px;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                background: #ED5D5C;
                color: #0F0F10;
            }
            QPushButton:disabled {
                color: #4A4A52;
                border-color: #4A4A52;
                background: transparent;
            }
        """)
        self.evidence_delete_btn.setEnabled(False)
        self.evidence_delete_btn.clicked.connect(self._delete_selected_evidence)
        btn_row.addWidget(self.evidence_delete_btn)
        layout.addLayout(btn_row)

        self.evidence_list = QListWidget()
        self.evidence_list.setStyleSheet("""
            QListWidget {
                background: #141418;
                border: 1px solid #1E1E22;
                border-radius: 8px;
                padding: 4px;
            }
            QListWidget::item {
                color: #E7ECEF;
                padding: 8px 12px;
                border-radius: 6px;
            }
            QListWidget::item:selected {
                background: #1E1E22;
            }
            QListWidget::item:hover {
                background: #1A1A1E;
            }
        """)
        self.evidence_list.currentItemChanged.connect(
            lambda curr, prev: self.evidence_delete_btn.setEnabled(curr is not None)
        )
        layout.addWidget(self.evidence_list)
        self._reload_evidences()
        return tab

    def _reload_evidences(self):
        if not hasattr(self, "evidence_list"):
            return
        self.evidence_list.clear()
        from core.database import get_connection
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM evidences WHERE project_id = ? ORDER BY created_at DESC",
            (self._project_id,)
        ).fetchall()
        conn.close()
        for row in rows:
            ev_icon = {"Captura": 0xF030, "Documento": 0xF15B, "Diagrama": 0xF542,
                       "Video": 0xF03D, "Resultado": 0xF080}.get(row["type"], 0xF0C6)
            item = QListWidgetItem(f"  {row['title']}  —  {row['type']}")
            item.setIcon(fa_pixmap(ev_icon, 14, "#D9D9DD"))
            item.setData(Qt.ItemDataRole.UserRole, row["id"])
            self.evidence_list.addItem(item)

    def _add_evidence(self):
        from ui.dialogs.evidence_dialog import EvidenceDialog
        dlg = EvidenceDialog(self._project_id, self)
        if dlg.exec():
            self._reload_evidences()

    def _delete_evidence(self, item):
        ev_id = item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(self, "Eliminar", "¿Eliminar esta evidencia?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            EvidenceRepository.delete(ev_id)
            self._reload_evidences()

    # ─── Lessons Tab ──────────────────────────────────────
    def _build_lessons_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(16)

        if not self._project_id:
            note = QLabel("Guarda el proyecto primero para agregar lecciones.")
            note.setStyleSheet("color: #6B6B73; font-size: 13px;")
            layout.addWidget(note)
            layout.addStretch()
            return tab

        btn_row = QHBoxLayout()
        add_btn = QPushButton("+ Agregar Lección")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(self._add_lesson)
        btn_row.addWidget(add_btn)
        btn_row.addStretch()
        self.lessons_delete_btn = QPushButton("Eliminar")
        self.lessons_delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.lessons_delete_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #ED5D5C;
                border: 1px solid #ED5D5C;
                border-radius: 8px;
                padding: 7px 16px;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                background: #ED5D5C;
                color: #0F0F10;
            }
            QPushButton:disabled {
                color: #4A4A52;
                border-color: #4A4A52;
                background: transparent;
            }
        """)
        self.lessons_delete_btn.setEnabled(False)
        self.lessons_delete_btn.clicked.connect(self._delete_selected_lesson)
        btn_row.addWidget(self.lessons_delete_btn)
        layout.addLayout(btn_row)

        self.lessons_list = QListWidget()
        self.lessons_list.setStyleSheet("""
            QListWidget {
                background: #141418;
                border: 1px solid #1E1E22;
                border-radius: 8px;
                padding: 4px;
            }
            QListWidget::item {
                color: #D9D9DD;
                padding: 10px 12px;
                border-radius: 6px;
            }
            QListWidget::item:selected { background: #1E1E22; }
            QListWidget::item:hover { background: #1A1A1E; }
        """)
        self.lessons_list.setWordWrap(True)
        self.lessons_list.currentItemChanged.connect(
            lambda curr, prev: self.lessons_delete_btn.setEnabled(curr is not None)
        )
        layout.addWidget(self.lessons_list)
        self._reload_lessons()
        return tab

    def _reload_lessons(self):
        if not hasattr(self, "lessons_list"):
            return
        self.lessons_list.clear()
        from core.database import get_connection
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM lessons WHERE project_id = ? ORDER BY created_at DESC",
            (self._project_id,)
        ).fetchall()
        conn.close()
        for row in rows:
            item = QListWidgetItem(f"  {row['content']}")
            item.setIcon(fa_pixmap(0xF111, 12, "#D9D9DD"))
            item.setData(Qt.ItemDataRole.UserRole, row["id"])
            self.lessons_list.addItem(item)

    def _add_lesson(self):
        text, ok = QInputDialog.getMultiLineText(
            self, "Nueva Lección Aprendida",
            "Describe la lección o aprendizaje obtenido:"
        )
        if ok and text.strip():
            LessonRepository.add(self._project_id, text.strip())
            self._reload_lessons()

    def _delete_selected_evidence(self):
        item = self.evidence_list.currentItem()
        if not item:
            return
        ev_id = item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(self, "Eliminar", "¿Eliminar esta evidencia?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            EvidenceRepository.delete(ev_id)
            self._reload_evidences()

    def _delete_selected_lesson(self):
        item = self.lessons_list.currentItem()
        if not item:
            return
        lesson_id = item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(self, "Eliminar", "¿Eliminar esta lección?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            LessonRepository.delete(lesson_id)
            self._reload_lessons()

    # ─── Load / Save ──────────────────────────────────────
    def _load_project(self):
        self._project = ProjectRepository.get_by_id(self._project_id)
        if not self._project:
            return

        self.dialog_title.setText("Editar Proyecto")
        self.title_input.setText(self._project.title)

        # Category
        idx = self.category_combo.findData(self._project.category)
        if idx >= 0:
            self.category_combo.setCurrentIndex(idx)

        idx = self.status_combo.findData(self._project.status)
        if idx >= 0:
            self.status_combo.setCurrentIndex(idx)

        self.period_start.setText(self._project.period_start or "")
        self.period_end.setText(self._project.period_end or "")
        self.featured_check.setChecked(self._project.featured)

        self.need_input.setPlainText(self._project.need or "")
        self.summary_input.setPlainText(self._project.summary or "")
        self.solution_input.setPlainText(self._project.solution or "")
        self.result_input.setPlainText(self._project.result or "")
        self.observations_input.setPlainText(self._project.observations or "")

        self.topics_editor.set_tags(self._project.topics)
        self.skills_editor.set_tags(self._project.skills)
        self.techs_editor.set_tags(self._project.technologies)

    def _save(self):
        title = self.title_input.text().strip()
        if not title:
            QMessageBox.warning(self, "Campo requerido", "El título del proyecto es obligatorio.")
            self.tabs.setCurrentIndex(0)
            self.title_input.setFocus()
            return

        p = self._project or Project()
        p.title = title
        p.category = self.category_combo.currentData() or ""
        p.status = self.status_combo.currentData()
        p.visibility = "Privado"
        p.period_start = self.period_start.text().strip()
        p.period_end = self.period_end.text().strip()
        p.featured = self.featured_check.isChecked()
        p.need = self.need_input.toPlainText().strip()
        p.summary = self.summary_input.toPlainText().strip()
        p.solution = self.solution_input.toPlainText().strip()
        p.result = self.result_input.toPlainText().strip()
        p.observations = self.observations_input.toPlainText().strip()
        p.topics = self.topics_editor.get_tags()
        p.skills = self.skills_editor.get_tags()
        p.technologies = self.techs_editor.get_tags()

        # Persist new taxonomy entries
        for tag in p.topics:
            TaxonomyRepository.add("topic", tag)
        for tag in p.skills:
            TaxonomyRepository.add("skill", tag)
        for tag in p.technologies:
            TaxonomyRepository.add("technology", tag)

        is_new = self._project_id is None
        saved = ProjectRepository.save(p)
        self._project_id = saved.id
        self._project = saved

        if is_new:
            self.tabs.removeTab(4)
            self.tabs.removeTab(3)
            self.tabs.addTab(self._build_evidence_tab(), "Evidencias")
            self.tabs.addTab(self._build_lessons_tab(), "Lecciones")

        self.saved.emit(saved.id)
        self.accept()
