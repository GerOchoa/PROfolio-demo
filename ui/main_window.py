import os

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QStackedWidget,
    QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QPixmap

from ui.styles import MAIN_STYLESHEET
from ui.widgets.sidebar import Sidebar
from ui.views.dashboard import DashboardView
from ui.views.stories import StoriesView
from ui.views.taxonomy import TaxonomyView
from ui.views.project_detail import ProjectDetailView
from config import ASSETS
from utils.helpers import resource_path


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mi Historia Profesional")
        self.setMinimumSize(1100, 700)
        self.resize(1280, 800)
        self.setStyleSheet(MAIN_STYLESHEET)
        self._set_favicon()
        self._build_ui()

    def _set_favicon(self):
        rel = ASSETS.get("favicon")
        if rel:
            path = resource_path(rel)
            if os.path.exists(path):
                self.setWindowIcon(QIcon(path))

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.nav_changed.connect(self._navigate)
        self.sidebar.export_pdf.connect(self._export_all_pdf)
        self.sidebar.edit_profile.connect(self._edit_profile)
        layout.addWidget(self.sidebar)

        self.stack = QStackedWidget()
        self.stack.setObjectName("content_area")
        layout.addWidget(self.stack, 1)

        self.dashboard = DashboardView()
        self.taxonomy_view = TaxonomyView()
        self.project_detail = ProjectDetailView()
        self.stories_view = StoriesView()

        self.stack.addWidget(self.dashboard)         # index 0
        self.stack.addWidget(self.project_detail)     # index 1
        self.stack.addWidget(self.taxonomy_view)      # index 2
        self.stack.addWidget(self.stories_view)       # index 3

        self._view_map = {
            "dashboard": 0,
            "project_detail": 1,
            "taxonomy": 2,
            "stories": 3,
        }
        self._detail_origin = "dashboard"  # vista a la que vuelve el detalle

        self.dashboard.open_project.connect(self._open_project_detail)
        self.dashboard.new_project.connect(self._new_project)

        self.stories_view.open_project.connect(
            lambda pid: self._open_project_detail(pid, origin="stories")
        )

        self.project_detail.go_back.connect(lambda: self._navigate(self._detail_origin))
        self.project_detail.edit_project.connect(self._open_project_edit)
        self.project_detail.project_deleted.connect(self._on_project_deleted)

        self.stack.setCurrentIndex(0)

    def _navigate(self, key):
        idx = self._view_map.get(key, 0)
        self.stack.setCurrentIndex(idx)
        self.sidebar.set_active(key)

        if key == "dashboard":
            self.dashboard.refresh()
            self.sidebar.refresh_stats()
        elif key == "stories":
            self.stories_view.refresh()

    def _open_project_detail(self, project_id, origin="dashboard"):
        self._detail_origin = origin
        self.project_detail.load_project(project_id)
        self.stack.setCurrentIndex(1)

    def _open_project_edit(self, project_id):
        from ui.dialogs.project_form import ProjectFormDialog
        dlg = ProjectFormDialog(project_id=project_id, parent=self)
        dlg.saved.connect(self._on_detail_saved)
        dlg.exec()

    def _new_project(self):
        from ui.dialogs.project_form import ProjectFormDialog
        dlg = ProjectFormDialog(project_id=None, parent=self)
        dlg.saved.connect(self._on_new_saved)
        dlg.exec()

    def _on_detail_saved(self, project_id):
        self.project_detail.load_project(project_id)
        self.sidebar.refresh_stats()

    def _on_new_saved(self, project_id):
        self._navigate("dashboard")
        self.dashboard.refresh()
        self.sidebar.refresh_stats()

    def _edit_profile(self):
        from ui.dialogs.profile_edit import ProfileEditDialog
        dlg = ProfileEditDialog(parent=self)
        dlg.saved.connect(self.sidebar.refresh_profile)
        dlg.exec()

    def _on_project_deleted(self, project_id):
        self._navigate("dashboard")
        self.dashboard.refresh()
        self.sidebar.refresh_stats()

    def _export_all_pdf(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Exportar todos los proyectos a PDF", "portfolio_completo.pdf",
            "PDF (*.pdf)"
        )
        if not path:
            return
        try:
            from utils.pdf_exporter import export_all_projects_to_pdf
            export_all_projects_to_pdf(path)
            QMessageBox.information(self, "Exportado", f"PDF guardado en:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo exportar el PDF:\n{e}")
