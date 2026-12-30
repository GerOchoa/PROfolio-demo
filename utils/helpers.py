import os
import sys
import shutil
from pathlib import Path


def get_evidence_dir(project_id):
    path = os.path.join(get_data_path("evidences"), str(project_id))
    os.makedirs(path, exist_ok=True)
    return path


def copy_evidence_file(source_path, project_id):
    dest_dir = get_evidence_dir(project_id)
    filename = os.path.basename(source_path)
    dest_path = os.path.join(dest_dir, filename)
    shutil.copy2(source_path, dest_path)
    return os.path.join("evidences", str(project_id), filename)


def resolve_evidence_path(relative_path):
    return os.path.join(get_data_path(""), relative_path)


def resource_path(relative_path):
    """Get absolute path to resource — works for dev and PyInstaller bundle."""
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


def get_data_path(filename):
    """Return writable data path next to the executable or in project root."""
    if hasattr(sys, "_MEIPASS"):
        # Running as compiled exe — place DB beside the executable
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, filename)


def format_period(start, end):
    if start and end:
        return f"{start} – {end}"
    elif start:
        return f"Desde {start}"
    elif end:
        return f"Hasta {end}"
    return "—"


def truncate_text(text, max_chars=120):
    if not text:
        return ""
    text = text.strip()
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0] + "…"


STATUS_COLORS = {
    "Completado": "#0F7173",
    "En Progreso": "#ED5D5C",
    "Pausado": "#6B6B73",
    "Archivado": "#2A2A2E",
}

VISIBILITY_COLORS = {
    "Público": "#0F7173",
    "Privado": "#6B6B73",
    "Confidencial": "#ED5D5C",
}
