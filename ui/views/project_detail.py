import os

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QFileDialog, QMessageBox, QSizePolicy,
    QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from core.models import ProjectRepository
from ui.widgets.common import StatusBadge, ChipLabel
from ui.icons import FAIcon, fa_pixmap
from utils.helpers import format_period, resolve_evidence_path


class ProjectDetailView(QWidget):
    go_back = pyqtSignal()
    edit_project = pyqtSignal(int)
    project_deleted = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._project_id = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Toolbar
        toolbar = QWidget()
        toolbar.setObjectName("toolbar_detail")
        toolbar.setFixedHeight(56)
        toolbar.setStyleSheet("#toolbar_detail { background: #0A0A0B; border-bottom: 1px solid #1A1A1E; }")
        tb = QHBoxLayout(toolbar)
        tb.setContentsMargins(24, 0, 24, 0)

        back_btn = QPushButton("  Volver")
        back_btn.setIcon(fa_pixmap(0xF060, 14))
        back_btn.setObjectName("icon_btn")
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.clicked.connect(self.go_back.emit)
        tb.addWidget(back_btn)

        tb.addStretch()

        self.pdf_btn = QPushButton("  PDF")
        self.pdf_btn.setIcon(fa_pixmap(0xF1C1, 14))
        self.pdf_btn.setObjectName("default_btn")
        self.pdf_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.pdf_btn.clicked.connect(self._export_pdf)
        tb.addWidget(self.pdf_btn)

        self.edit_btn = QPushButton("  Editar")
        self.edit_btn.setIcon(fa_pixmap(0xF044, 14))
        self.edit_btn.setObjectName("default_btn")
        self.edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.edit_btn.clicked.connect(self._on_edit)
        tb.addWidget(self.edit_btn)

        self.delete_btn = QPushButton("  Eliminar")
        self.delete_btn.setIcon(fa_pixmap(0xF2ED, 14))
        self.delete_btn.setObjectName("danger_btn")
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_btn.clicked.connect(self._on_delete)
        tb.addWidget(self.delete_btn)

        layout.addWidget(toolbar)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.container = QWidget()
        self._content_layout = QVBoxLayout(self.container)
        self._content_layout.setContentsMargins(40, 28, 40, 40)
        self._content_layout.setSpacing(16)

        scroll.setWidget(self.container)
        layout.addWidget(scroll)

        self._project = None

    def load_project(self, project_id):
        self._project_id = project_id
        self._project = ProjectRepository.get_by_id(project_id)
        if not self._project:
            return
        self._rebuild()

    def _rebuild(self):
        self._clear_layout(self._content_layout)
        p = self._project
        if not p:
            return

        # ── Hero: título grande con glow coral ──
        hero_card = QWidget()
        hero_card.setObjectName("detail_card")
        hero_layout = QVBoxLayout(hero_card)
        hero_layout.setContentsMargins(24, 20, 24, 18)
        hero_layout.setSpacing(8)

        hero_title = QLabel(p.title)
        hero_title.setObjectName("hero_project_title")
        hero_title.setWordWrap(True)

        glow = QGraphicsDropShadowEffect()
        glow.setBlurRadius(22)
        glow.setColor(QColor("#ED5D5C"))
        glow.setOffset(0, 0)
        hero_title.setGraphicsEffect(glow)

        hero_layout.addWidget(hero_title)

        if p.summary:
            summary_lbl = QLabel(p.summary)
            summary_lbl.setObjectName("hero_summary")
            summary_lbl.setWordWrap(True)
            hero_layout.addWidget(summary_lbl)

        period_str = format_period(p.period_start, p.period_end)
        if period_str and period_str != "—":
            period_lbl = QLabel(period_str)
            period_lbl.setStyleSheet("font-size: 11px; color: #4A4A52;")
            hero_layout.addWidget(period_lbl)

        self._content_layout.addWidget(hero_card)

        # ── Top card: category / star + status ──
        top_card = QWidget()
        top_card.setObjectName("detail_card")
        top_layout = QVBoxLayout(top_card)
        top_layout.setContentsMargins(20, 14, 20, 14)
        top_layout.setSpacing(0)

        top_row = QHBoxLayout()
        if p.category:
            cat = QLabel(p.category)
            cat.setStyleSheet("font-size: 11px; font-weight: 700; color: #4AAEB0; letter-spacing: 1px; text-transform: uppercase;")
            top_row.addWidget(cat)
        top_row.addStretch()
        if p.featured:
            star = QLabel("  Destacado")
            star.setStyleSheet("font-family: \"General Sans\"; font-size: 11px; font-weight: 600; color: #ED5D5C; margin-right: 8px;")
            star_row = QHBoxLayout()
            star_row.setSpacing(4)
            star_icon = FAIcon(0xF005, size=11, color="#ED5D5C")
            star_row.addWidget(star_icon)
            star_row.addWidget(star)
            top_row.addLayout(star_row)
        top_row.addWidget(StatusBadge(p.status))
        top_layout.addLayout(top_row)

        self._content_layout.addWidget(top_card)

        # ── Middle row: Necesidad | Solución ──
        mid_row = QHBoxLayout()
        mid_row.setSpacing(16)

        need_card = QWidget()
        need_card.setObjectName("detail_card")
        need_layout = QVBoxLayout(need_card)
        need_layout.setContentsMargins(20, 16, 20, 16)
        need_layout.setSpacing(8)
        need_title = QLabel("NECESIDAD / CONTEXTO")
        need_title.setObjectName("detail_title_yellow")
        need_layout.addWidget(need_title)
        need_text = QLabel(p.need or "—")
        need_text.setStyleSheet("font-family: \"Mononoki Nerd Font Mono\", \"Courier New\", monospace; font-size: 12px; color: #D9D9DD; line-height: 1.6;")
        need_text.setWordWrap(True)
        need_layout.addWidget(need_text)
        mid_row.addWidget(need_card)

        sol_card = QWidget()
        sol_card.setObjectName("detail_card")
        sol_layout = QVBoxLayout(sol_card)
        sol_layout.setContentsMargins(20, 16, 20, 16)
        sol_layout.setSpacing(8)
        sol_title = QLabel("SOLUCI\u00D3N")
        sol_title.setObjectName("detail_title_teal")
        sol_layout.addWidget(sol_title)
        sol_text = QLabel(p.solution or "—")
        sol_text.setStyleSheet("font-family: \"Mononoki Nerd Font Mono\", \"Courier New\", monospace; font-size: 12px; color: #D9D9DD; line-height: 1.6;")
        sol_text.setWordWrap(True)
        sol_layout.addWidget(sol_text)
        mid_row.addWidget(sol_card)

        self._content_layout.addLayout(mid_row)

        # ── Result card (full width) ──
        result_card = QWidget()
        result_card.setObjectName("detail_card")
        result_layout = QVBoxLayout(result_card)
        result_layout.setContentsMargins(20, 16, 20, 16)
        result_layout.setSpacing(8)
        result_title = QLabel("RESULTADO / IMPACTO")
        result_title.setObjectName("detail_title_coral")
        result_layout.addWidget(result_title)
        result_text = QLabel(p.result or "—")
        result_text.setStyleSheet("font-family: \"Mononoki Nerd Font Mono\", \"Courier New\", monospace; font-size: 12px; color: #D9D9DD; line-height: 1.6;")
        result_text.setWordWrap(True)
        result_layout.addWidget(result_text)
        self._content_layout.addWidget(result_card)

        # ── Observations card (internal notes, full width) ──
        if p.observations:
            obs_card = QWidget()
            obs_card.setObjectName("detail_card")
            obs_layout = QVBoxLayout(obs_card)
            obs_layout.setContentsMargins(20, 16, 20, 16)
            obs_layout.setSpacing(8)
            obs_title = QLabel("OBSERVACIONES")
            obs_title.setObjectName("detail_title_yellow")
            obs_layout.addWidget(obs_title)
            obs_text = QLabel(p.observations)
            obs_text.setStyleSheet("font-family: \"Mononoki Nerd Font Mono\", \"Courier New\", monospace; font-size: 12px; color: #D9D9DD; line-height: 1.6;")
            obs_text.setWordWrap(True)
            obs_layout.addWidget(obs_text)
            self._content_layout.addWidget(obs_card)

        # ── Tags row: Habilidades | Tecnologías ──
        tags_row = QHBoxLayout()
        tags_row.setSpacing(16)

        skills_card = QWidget()
        skills_card.setObjectName("detail_card")
        sk_layout = QVBoxLayout(skills_card)
        sk_layout.setContentsMargins(20, 16, 20, 16)
        sk_layout.setSpacing(8)
        sk_title = QLabel("HABILIDADES")
        sk_title.setObjectName("detail_title_teal")
        sk_layout.addWidget(sk_title)
        if p.skills:
            sk_chips = QHBoxLayout()
            sk_chips.setSpacing(4)
            for s in p.skills:
                sk_chips.addWidget(ChipLabel(s, variant="teal"))
            sk_chips.addStretch()
            sk_layout.addLayout(sk_chips)
        else:
            sk_empty = QLabel("—")
            sk_empty.setStyleSheet("font-size: 12px; color: #4A4A52;")
            sk_layout.addWidget(sk_empty)
        tags_row.addWidget(skills_card)

        tech_card = QWidget()
        tech_card.setObjectName("detail_card")
        tc_layout = QVBoxLayout(tech_card)
        tc_layout.setContentsMargins(20, 16, 20, 16)
        tc_layout.setSpacing(8)
        tc_title = QLabel("TECNOLOG\u00cdAS")
        tc_title.setObjectName("detail_title_coral")
        tc_layout.addWidget(tc_title)
        if p.technologies:
            tc_chips = QHBoxLayout()
            tc_chips.setSpacing(4)
            for t in p.technologies:
                tc_chips.addWidget(ChipLabel(t, variant="coral"))
            tc_chips.addStretch()
            tc_layout.addLayout(tc_chips)
        else:
            tc_empty = QLabel("—")
            tc_empty.setStyleSheet("font-size: 12px; color: #4A4A52;")
            tc_layout.addWidget(tc_empty)
        tags_row.addWidget(tech_card)

        self._content_layout.addLayout(tags_row)

        # ── Bottom row: Evidencias | Temas ──
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(16)

        has_ev = bool(p.evidences)
        has_topics = bool(p.topics)

        if has_ev:
            ev_card = QWidget()
            ev_card.setObjectName("detail_card")
            ev_layout = QVBoxLayout(ev_card)
            ev_layout.setContentsMargins(20, 16, 20, 16)
            ev_layout.setSpacing(8)
            ev_title = QLabel("EVIDENCIAS")
            ev_title.setObjectName("detail_title_teal")
            ev_layout.addWidget(ev_title)
            for ev in p.evidences:
                ev_row = QHBoxLayout()
                ev_row.setSpacing(6)
                bullet = FAIcon(0xF111, size=7, color="#ED5D5C")
                ev_row.addWidget(bullet)
                ev_label = QLabel(ev["title"])
                ev_label.setStyleSheet("font-family: \"Mononoki Nerd Font Mono\", \"Courier New\", monospace; font-size: 11px; color: #D9D9DD; text-decoration: underline;")
                ev_label.setCursor(Qt.CursorShape.PointingHandCursor)
                if ev.get("file_path"):
                    fp = ev["file_path"]
                    ev_label.mousePressEvent = lambda e, f=fp: self._open_file(f)
                ev_row.addWidget(ev_label)
                ev_row.addStretch()
                ev_layout.addLayout(ev_row)
            bottom_row.addWidget(ev_card)

        if has_topics:
            topics_card = QWidget()
            topics_card.setObjectName("detail_card")
            topics_layout = QVBoxLayout(topics_card)
            topics_layout.setContentsMargins(20, 16, 20, 16)
            topics_layout.setSpacing(8)
            topics_title = QLabel("TEMAS")
            topics_title.setObjectName("detail_title_coral")
            topics_layout.addWidget(topics_title)
            for topic in p.topics:
                topic_row = QHBoxLayout()
                topic_row.setSpacing(6)
                bullet = FAIcon(0xF111, size=7, color="#ED5D5C")
                topic_row.addWidget(bullet)
                topic_label = QLabel(topic)
                topic_label.setStyleSheet("font-family: \"Mononoki Nerd Font Mono\", \"Courier New\", monospace; font-size: 12px; color: #D9D9DD;")
                topic_label.setWordWrap(False)
                topic_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
                topic_row.addWidget(topic_label)
                topics_layout.addLayout(topic_row)
            bottom_row.addWidget(topics_card)

        if has_ev or has_topics:
            self._content_layout.addLayout(bottom_row)

        # ── Lessons card (full width, bottom) ──
        if p.lessons:
            lessons_card = QWidget()
            lessons_card.setObjectName("detail_card")
            lessons_layout = QVBoxLayout(lessons_card)
            lessons_layout.setContentsMargins(20, 16, 20, 16)
            lessons_layout.setSpacing(8)
            lessons_title = QLabel("LECCIONES APRENDIDAS")
            lessons_title.setObjectName("detail_title_yellow")
            lessons_layout.addWidget(lessons_title)
            for ls in p.lessons:
                ls_row = QHBoxLayout()
                ls_row.setContentsMargins(0, 0, 0, 0)
                ls_row.setSpacing(6)
                bullet = FAIcon(0xF111, size=7, color="#ED5D5C")
                ls_row.addWidget(bullet)
                ls_text = ls["content"] if isinstance(ls, dict) else str(ls)
                ls_label = QLabel(ls_text)
                ls_label.setStyleSheet("font-family: \"Mononoki Nerd Font Mono\", \"Courier New\", monospace; font-size: 12px; color: #D9D9DD;")
                ls_label.setWordWrap(True)
                ls_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
                ls_row.addWidget(ls_label)
                lessons_layout.addLayout(ls_row)
            self._content_layout.addWidget(lessons_card)

        self._content_layout.addStretch()

    @staticmethod
    def _clear_layout(layout):
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                ProjectDetailView._clear_layout(item.layout())

    def _open_file(self, file_path):
        full = resolve_evidence_path(file_path)
        if os.path.exists(full):
            os.startfile(full)

    def _export_pdf(self):
        if not self._project_id:
            return
        default_name = f"{self._project.title.replace(' ', '_')}.pdf" if self._project else "proyecto.pdf"
        path, _ = QFileDialog.getSaveFileName(
            self, "Exportar proyecto a PDF", default_name,
            "PDF (*.pdf)"
        )
        if not path:
            return
        try:
            from utils.pdf_exporter import export_project_to_pdf
            export_project_to_pdf(self._project_id, path)
            QMessageBox.information(self, "Exportado", f"PDF guardado en:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo exportar el PDF:\n{e}")

    def _on_edit(self):
        if self._project_id:
            self.edit_project.emit(self._project_id)

    def _on_delete(self):
        if self._project_id and self._project:
            from PyQt6.QtWidgets import QMessageBox
            reply = QMessageBox.question(
                self, "Confirmar eliminación",
                f"¿Eliminar el proyecto \"{self._project.title}\"?\nEsta acción no se puede deshacer.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                from core.models import ProjectRepository
                ProjectRepository.delete(self._project_id)
                self.project_deleted.emit(self._project_id)
