from core.database import get_connection
from datetime import datetime


class Project:
    def __init__(self, **kwargs):
        self.id = kwargs.get("id")
        self.title = kwargs.get("title", "")
        self.category = kwargs.get("category", "")
        self.status = kwargs.get("status", "En Progreso")
        self.featured = bool(kwargs.get("featured", False))
        self.visibility = kwargs.get("visibility", "Privado")
        self.period_start = kwargs.get("period_start", "")
        self.period_end = kwargs.get("period_end", "")
        self.need = kwargs.get("need", "")
        self.summary = kwargs.get("summary", "")
        self.solution = kwargs.get("solution", "")
        self.result = kwargs.get("result", "")
        self.observations = kwargs.get("observations", "")
        self.created_at = kwargs.get("created_at", "")
        self.updated_at = kwargs.get("updated_at", "")
        self.topics = kwargs.get("topics", [])
        self.skills = kwargs.get("skills", [])
        self.technologies = kwargs.get("technologies", [])
        self.evidences = kwargs.get("evidences", [])
        self.lessons = kwargs.get("lessons", [])


class ProjectRepository:

    @staticmethod
    def get_all(search=None, category=None, status=None, featured_only=False):
        conn = get_connection()
        cursor = conn.cursor()
        query = "SELECT * FROM projects WHERE 1=1"
        params = []

        if search:
            query += " AND (title LIKE ? OR summary LIKE ? OR need LIKE ?)"
            s = f"%{search}%"
            params.extend([s, s, s])
        if category:
            query += " AND category = ?"
            params.append(category)
        if status:
            query += " AND status = ?"
            params.append(status)
        if featured_only:
            query += " AND featured = 1"

        query += " ORDER BY featured DESC, updated_at DESC"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        projects = []
        for row in rows:
            p = Project(**dict(row))
            projects.append(p)
        return projects

    @staticmethod
    def get_by_id(project_id):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return None

        p = Project(**dict(row))

        cursor.execute("SELECT name FROM project_topics WHERE project_id = ?", (project_id,))
        p.topics = [r["name"] for r in cursor.fetchall()]

        cursor.execute("SELECT name FROM project_skills WHERE project_id = ?", (project_id,))
        p.skills = [r["name"] for r in cursor.fetchall()]

        cursor.execute("SELECT name FROM project_technologies WHERE project_id = ?", (project_id,))
        p.technologies = [r["name"] for r in cursor.fetchall()]

        cursor.execute("SELECT * FROM evidences WHERE project_id = ?", (project_id,))
        p.evidences = [dict(r) for r in cursor.fetchall()]

        cursor.execute("SELECT * FROM lessons WHERE project_id = ?", (project_id,))
        p.lessons = [dict(r) for r in cursor.fetchall()]

        conn.close()
        return p

    @staticmethod
    def save(project):
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()

        if project.id:
            cursor.execute("""
                UPDATE projects SET
                    title=?, category=?, status=?, featured=?, visibility=?,
                    period_start=?, period_end=?, need=?, summary=?, solution=?,
                    result=?, observations=?, updated_at=?
                WHERE id=?
            """, (
                project.title, project.category, project.status,
                1 if project.featured else 0, project.visibility,
                project.period_start, project.period_end,
                project.need, project.summary, project.solution,
                project.result, project.observations, now, project.id
            ))
        else:
            cursor.execute("""
                INSERT INTO projects
                    (title, category, status, featured, visibility,
                     period_start, period_end, need, summary, solution,
                     result, observations, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                project.title, project.category, project.status,
                1 if project.featured else 0, project.visibility,
                project.period_start, project.period_end,
                project.need, project.summary, project.solution,
                project.result, project.observations, now, now
            ))
            project.id = cursor.lastrowid

        # Replace tags
        cursor.execute("DELETE FROM project_topics WHERE project_id = ?", (project.id,))
        cursor.execute("DELETE FROM project_skills WHERE project_id = ?", (project.id,))
        cursor.execute("DELETE FROM project_technologies WHERE project_id = ?", (project.id,))

        for t in project.topics:
            cursor.execute("INSERT INTO project_topics (project_id, name) VALUES (?, ?)", (project.id, t))
        for s in project.skills:
            cursor.execute("INSERT INTO project_skills (project_id, name) VALUES (?, ?)", (project.id, s))
        for t in project.technologies:
            cursor.execute("INSERT INTO project_technologies (project_id, name) VALUES (?, ?)", (project.id, t))

        conn.commit()
        conn.close()
        return project

    @staticmethod
    def delete(project_id):
        conn = get_connection()
        conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def get_stats():
        conn = get_connection()
        cursor = conn.cursor()
        stats = {}

        cursor.execute("SELECT COUNT(*) as total FROM projects")
        stats["total"] = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) as featured FROM projects WHERE featured = 1")
        stats["featured"] = cursor.fetchone()["featured"]

        cursor.execute("SELECT COUNT(DISTINCT name) as topics FROM project_topics")
        stats["topics"] = cursor.fetchone()["topics"]

        cursor.execute("SELECT COUNT(DISTINCT name) as skills FROM project_skills")
        stats["skills"] = cursor.fetchone()["skills"]

        cursor.execute("SELECT COUNT(DISTINCT name) as technologies FROM project_technologies")
        stats["technologies"] = cursor.fetchone()["technologies"]

        cursor.execute("SELECT category, COUNT(*) as count FROM projects GROUP BY category ORDER BY count DESC LIMIT 5")
        stats["by_category"] = [dict(r) for r in cursor.fetchall()]

        cursor.execute("SELECT status, COUNT(*) as count FROM projects GROUP BY status")
        stats["by_status"] = {r["status"]: r["count"] for r in cursor.fetchall()}

        conn.close()
        return stats


class EvidenceRepository:
    @staticmethod
    def count_by_project(project_id):
        conn = get_connection()
        row = conn.execute(
            "SELECT COUNT(*) as cnt FROM evidences WHERE project_id = ?", (project_id,)
        ).fetchone()
        conn.close()
        return row["cnt"] if row else 0

    @staticmethod
    def add(project_id, ev_type, title, description="", file_path="", url=""):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO evidences (project_id, type, title, description, file_path, url)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (project_id, ev_type, title, description, file_path, url))
        conn.commit()
        ev_id = cursor.lastrowid
        conn.close()
        return ev_id

    @staticmethod
    def delete(ev_id):
        conn = get_connection()
        conn.execute("DELETE FROM evidences WHERE id = ?", (ev_id,))
        conn.commit()
        conn.close()


class LessonRepository:
    @staticmethod
    def add(project_id, content):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO lessons (project_id, content) VALUES (?, ?)", (project_id, content))
        conn.commit()
        lesson_id = cursor.lastrowid
        conn.close()
        return lesson_id

    @staticmethod
    def delete(lesson_id):
        conn = get_connection()
        conn.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,))
        conn.commit()
        conn.close()


class TaxonomyRepository:
    @staticmethod
    def get_all(tag_type):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM taxonomy_tags WHERE type = ? ORDER BY name", (tag_type,))
        results = [r["name"] for r in cursor.fetchall()]
        conn.close()
        return results

    @staticmethod
    def add(tag_type, name):
        conn = get_connection()
        conn.execute("INSERT OR IGNORE INTO taxonomy_tags (type, name) VALUES (?, ?)", (tag_type, name))
        conn.commit()
        conn.close()

    @staticmethod
    def get_categories():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM categories ORDER BY name")
        results = [r["name"] for r in cursor.fetchall()]
        conn.close()
        return results

    @staticmethod
    def add_category(name):
        conn = get_connection()
        conn.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", (name,))
        conn.commit()
        conn.close()

    @staticmethod
    def delete_category(name):
        conn = get_connection()
        conn.execute("DELETE FROM categories WHERE name = ?", (name,))
        conn.commit()
        conn.close()


class StoryRepository:
    """Historias: secuencias ordenadas de pasos que agrupan proyectos."""

    @staticmethod
    def get_all():
        conn = get_connection()
        stories = [dict(r) for r in conn.execute("SELECT * FROM stories ORDER BY id")]
        by_id = {}
        for story in stories:
            story["steps"] = []
            by_id[story["id"]] = story
        rows = conn.execute("""
            SELECT s.story_id, s.label, s.project_id,
                   p.title AS project_title, p.status AS project_status
            FROM story_steps s
            LEFT JOIN projects p ON p.id = s.project_id
            ORDER BY s.story_id, s.position
        """)
        for r in rows:
            by_id[r["story_id"]]["steps"].append(dict(r))
        conn.close()
        return stories

    @staticmethod
    def save(story_id, title, description, steps):
        """Crea o actualiza una historia. steps: lista de (label, project_id | None)."""
        conn = get_connection()
        cursor = conn.cursor()
        if story_id:
            cursor.execute(
                "UPDATE stories SET title = ?, description = ? WHERE id = ?",
                (title, description, story_id)
            )
            cursor.execute("DELETE FROM story_steps WHERE story_id = ?", (story_id,))
        else:
            cursor.execute(
                "INSERT INTO stories (title, description) VALUES (?, ?)", (title, description)
            )
            story_id = cursor.lastrowid
        cursor.executemany(
            "INSERT INTO story_steps (story_id, position, label, project_id) VALUES (?, ?, ?, ?)",
            [(story_id, i, label, pid) for i, (label, pid) in enumerate(steps)]
        )
        conn.commit()
        conn.close()
        return story_id

    @staticmethod
    def delete(story_id):
        conn = get_connection()
        conn.execute("DELETE FROM stories WHERE id = ?", (story_id,))
        conn.commit()
        conn.close()
