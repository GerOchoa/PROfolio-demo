import sqlite3
import os
from utils.helpers import resource_path, get_data_path


def get_connection():
    db_path = get_data_path("knowledge_base.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Historias de ejemplo: (título, descripción, [(paso, título exacto del proyecto o None)])
DEFAULT_STORIES = [
    ("Cadena de evidencia", "", [
        ("Nomencla", None),
        ("Hashes", None),
        ("Informes", "Generador automático de informes en Python (.docx)"),
    ]),
    ("Diagnóstico → soluciones", "", [
        ("RobaTiempos", "Evaluador de RobaTiempos"),
        ("Vehículos", None),
        ("Órdenes de trabajo", "Gestión de Órdenes de Trabajo - Power App"),
        ("Vigiladores", None),
        ("Caja", None),
    ]),
    ("Salud de infraestructura", "", [
        ("Base de equipos", "Análisis y Diseño de Base de Datos de equipos de monitoreo"),
        ("Relevamiento", None),
        ("SEIN", None),
        ("Contraseñas", "Generador de contraseñas seguras con encriptación"),
    ]),
    ("Datos → decisiones", "", [
        ("Aforo", "Sistema de aforo mediante formularios con QR"),
        ("Auditorías", None),
        ("Power BI", "Dashboards operativos en Power BI"),
        ("Dirección", None),
    ]),
]


def _seed_stories(cursor):
    """Carga las historias de ejemplo, vinculando los proyectos que existan."""
    ids = {r["title"]: r["id"] for r in cursor.execute("SELECT id, title FROM projects")}
    linked = {p for _, _, steps in DEFAULT_STORIES for _, p in steps if p}
    if not linked & set(ids):
        return  # base nueva o de otra persona: empezar sin historias
    for title, description, steps in DEFAULT_STORIES:
        cursor.execute(
            "INSERT INTO stories (title, description) VALUES (?, ?)", (title, description)
        )
        story_id = cursor.lastrowid
        for pos, (label, project_title) in enumerate(steps):
            cursor.execute(
                "INSERT INTO story_steps (story_id, position, label, project_id) VALUES (?, ?, ?, ?)",
                (story_id, pos, label, ids.get(project_title))
            )


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    # Las historias de ejemplo se cargan una sola vez, al crear la tabla
    stories_exist = cursor.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'stories'"
    ).fetchone()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT,
            status TEXT DEFAULT 'En Progreso',
            featured INTEGER DEFAULT 0,
            visibility TEXT DEFAULT 'Privado',
            period_start TEXT,
            period_end TEXT,
            need TEXT,
            summary TEXT,
            solution TEXT,
            result TEXT,
            observations TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS project_topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS project_skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS project_technologies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS evidences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            file_path TEXT,
            url TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS taxonomy_tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            name TEXT NOT NULL,
            UNIQUE(type, name)
        );

        CREATE TABLE IF NOT EXISTS stories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS story_steps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            story_id INTEGER NOT NULL,
            position INTEGER NOT NULL,
            label TEXT NOT NULL,
            project_id INTEGER,
            FOREIGN KEY (story_id) REFERENCES stories(id) ON DELETE CASCADE,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL
        );
    """)

    # Seed default categories
    default_categories = [
        "Automatización", "Business Intelligence", "Transformación Digital",
        "Seguridad Electrónica", "Desarrollo de Software", "Analítica de Datos",
        "Arquitectura de Sistemas", "Gestión de Proyectos", "Consultoría"
    ]
    for cat in default_categories:
        cursor.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", (cat,))

    # Seed default taxonomy tags
    default_tags = {
        "topic": ["Automatización", "CCTV", "Cloud",
                   "Documentación", "Estandarización de la Información",
                   "Integración de Sistemas", "Machine Learning"],
        "skill": ["Análisis Exploratorio", "Analítica de Datos",
                  "Arquitectura", "Automatización", "Comunicación",
                  "Diseño de Soluciones", "Gestión de Cambio",
                  "Integración de Sistemas", "Liderazgo Técnico",
                  "Modelado de Datos", "Resolución de Problemas",
                  "Seguridad Electrónica", "Transformación Digital"],
        "technology": ["CSV", "Excel", "Pandas", "Power Automate", "Power BI",
                       "PyQt6", "Python", "React", "SharePoint", "SQL", "TypeScript"]
    }
    for tag_type, tags in default_tags.items():
        for tag in tags:
            cursor.execute(
                "INSERT OR IGNORE INTO taxonomy_tags (type, name) VALUES (?, ?)",
                (tag_type, tag)
            )

    if not stories_exist:
        _seed_stories(cursor)

    conn.commit()
    conn.close()
