import os
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from config import PROFILE
from core.models import ProjectRepository, StoryRepository
from utils.helpers import resource_path, format_period

ACCENT = HexColor("#ED5D5C")
TEAL = HexColor("#0F7173")
DARK_BG = HexColor("#0F0F10")
CARD_BG = HexColor("#1A1A1E")
TEXT_MAIN = HexColor("#303A3A")
TEXT_MUTED = HexColor("#8A8A92")
TEXT_DIM = HexColor("#3D3D3F")

_manrope_registered = False


def _register_fonts():
    global _manrope_registered
    if _manrope_registered:
        return
    manrope_path = resource_path("assets/fonts/Manrope-Regular.ttf")
    if os.path.exists(manrope_path):
        pdfmetrics.registerFont(TTFont("Manrope", manrope_path))
        pdfmetrics.registerFont(TTFont("Manrope-Bold", manrope_path))
    _manrope_registered = True


def _styles():
    _register_fonts()
    FAM = "Manrope" if _manrope_registered else "Helvetica"
    return {
        "title": ParagraphStyle("Title", fontName=FAM, fontSize=22, leading=28,
                                textColor=ACCENT, spaceAfter=4, alignment=TA_LEFT),
        "subtitle": ParagraphStyle("Subtitle", fontName=FAM, fontSize=11, leading=15,
                                   textColor=TEXT_MUTED, spaceAfter=2, alignment=TA_LEFT),
        "project_title": ParagraphStyle("ProjTitle", fontName=FAM, fontSize=16, leading=20,
                                        textColor=HexColor("#000000"), spaceBefore=12, spaceAfter=4),
        "story_title": ParagraphStyle("StoryTitle", fontName=FAM, fontSize=20, leading=26,
                                      textColor=ACCENT, spaceAfter=4),
        "story_chain": ParagraphStyle("StoryChain", fontName=FAM, fontSize=11, leading=16,
                                      textColor=TEXT_MUTED, spaceAfter=4),
        "story_step": ParagraphStyle("StoryStep", fontName=FAM, fontSize=9, leading=12,
                                     textColor=TEAL, spaceBefore=10),
        "section_title": ParagraphStyle("SecTitle", fontName=FAM, fontSize=9, leading=12,
                                        textColor=ACCENT, spaceBefore=10, spaceAfter=4,
                                        textTransform="uppercase"),
        "body": ParagraphStyle("Body", fontName=FAM, fontSize=10, leading=14,
                               textColor=TEXT_MAIN, spaceAfter=6, alignment=TA_JUSTIFY),
        "body_muted": ParagraphStyle("BodyMuted", fontName=FAM, fontSize=9, leading=12,
                                     textColor=TEXT_MUTED, spaceAfter=4),
        "tag": ParagraphStyle("Tag", fontName=FAM, fontSize=8, leading=10,
                              textColor=TEAL, spaceAfter=2),
        "bullet": ParagraphStyle("Bullet", fontName=FAM, fontSize=9, leading=13,
                                 textColor=TEXT_MAIN, leftIndent=12, spaceAfter=2,
                                 bulletIndent=0),
        "footer": ParagraphStyle("Footer", fontName=FAM, fontSize=7, leading=9,
                                 textColor=TEXT_DIM, alignment=TA_LEFT),
        "contact": ParagraphStyle("Contact", fontName=FAM, fontSize=9, leading=13,
                                  textColor=TEXT_MUTED, alignment=TA_LEFT),
    }


def _hr():
    return HRFlowable(width="100%", thickness=0.5, color=HexColor("#2A2A2E"),
                      spaceBefore=6, spaceAfter=6)


def _section(title, styles):
    return Paragraph(title.upper(), styles["section_title"])


def _tag_line(items, styles):
    if not items:
        return Paragraph("—", styles["body_muted"])
    return Paragraph("  •  ".join(items), styles["tag"])


def _build_contact_table(styles):
    contact_data = [
        [Paragraph(f"<b>{PROFILE['first_name']} {PROFILE['last_name']}</b>",
                   styles["title"])],
        [Paragraph(PROFILE.get("title", ""), styles["subtitle"])],
        [Paragraph(f"{PROFILE.get('email', '')}  |  {PROFILE.get('phone', '')}",
                   styles["contact"])],
    ]
    if PROFILE.get("about"):
        contact_data.append([Paragraph(PROFILE["about"], styles["body_muted"])])

    t = Table(contact_data, colWidths=[460])
    t.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    return t


def _build_project_section(project, styles):
    elements = []

    elements.append(Paragraph(project.title, styles["project_title"]))

    meta_parts = []
    if project.category:
        meta_parts.append(f"<b>Categoría:</b> {project.category}")
    if project.status:
        meta_parts.append(f"<b>Estado:</b> {project.status}")
    period = format_period(project.period_start, project.period_end)
    if period and period != "—":
        meta_parts.append(f"<b>Período:</b> {period}")
    if meta_parts:
        elements.append(Paragraph("  |  ".join(meta_parts), styles["body_muted"]))

    elements.append(_hr())

    if project.need:
        elements.append(_section("Necesidad", styles))
        elements.append(Paragraph(project.need, styles["body"]))

    if project.summary:
        elements.append(_section("Resumen", styles))
        elements.append(Paragraph(project.summary, styles["body"]))

    if project.solution:
        elements.append(_section("Solución", styles))
        elements.append(Paragraph(project.solution, styles["body"]))

    if project.result:
        elements.append(_section("Resultado / Impacto", styles))
        elements.append(Paragraph(project.result, styles["body"]))

    if project.observations:
        elements.append(_section("Observaciones", styles))
        elements.append(Paragraph(project.observations, styles["body"]))

    if project.topics:
        elements.append(_section("Temas", styles))
        elements.append(_tag_line(project.topics, styles))

    if project.skills:
        elements.append(_section("Habilidades", styles))
        elements.append(_tag_line(project.skills, styles))

    if project.technologies:
        elements.append(_section("Tecnologías", styles))
        elements.append(_tag_line(project.technologies, styles))

    if project.evidences:
        elements.append(_section("Evidencias", styles))
        for ev in project.evidences:
            ev_text = ev["title"]
            if ev.get("description"):
                ev_text += f" — {ev['description']}"
            elements.append(Paragraph(f"• {ev_text}", styles["bullet"]))

    if project.lessons:
        elements.append(_section("Lecciones Aprendidas", styles))
        for ls in project.lessons:
            content = ls["content"] if isinstance(ls, dict) else str(ls)
            elements.append(Paragraph(f"• {content}", styles["bullet"]))

    elements.append(Spacer(1, 12))
    return elements


def _build_story_section(story, projects, first_seen, styles):
    """Una historia: título, cadena de pasos y sus proyectos en orden.

    projects: {id: Project}. first_seen: {id: título de la historia donde ya se
    detalló}; se actualiza acá para no repetir la ficha en otra historia.
    """
    # En la cadena van todos los pasos; en teal, los que tienen proyecto
    chain = "  →  ".join(
        f'<font color="#0F7173">{escape(st["label"])}</font>'
        if st["project_id"] in projects else escape(st["label"])
        for st in story["steps"]
    )
    header = [Paragraph(escape(story["title"]), styles["story_title"])]
    if story["description"]:
        header.append(Paragraph(escape(story["description"]), styles["body"]))
    header += [Paragraph(chain, styles["story_chain"]), _hr()]

    elements = []
    for step in story["steps"]:
        project = projects.get(step["project_id"])
        if not project:
            continue
        block = [Paragraph(escape(step["label"]).upper(), styles["story_step"])]
        if project.id in first_seen:
            block.append(Paragraph(escape(project.title), styles["project_title"]))
            block.append(Paragraph(
                f"Detallado en «{escape(first_seen[project.id])}».", styles["body_muted"]))
        else:
            first_seen[project.id] = story["title"]
            block.extend(_build_project_section(project, styles))
        # El encabezado de la historia no se separa de su primer proyecto
        elements.append(KeepTogether(header + block))
        header = []
    return elements


def export_project_to_pdf(project_id, output_path):
    _register_fonts()
    styles = _styles()

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=20*mm, bottomMargin=20*mm,
    )

    story = []
    story.append(_build_contact_table(styles))
    story.append(_hr())

    project = ProjectRepository.get_by_id(project_id)
    if not project:
        return False

    story.extend(_build_project_section(project, styles))

    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(TEXT_DIM)
        canvas.drawCentredString(A4[0] / 2, 12*mm,
                                  f"Generado por PROfolio — Página {doc.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    return True


def export_all_projects_to_pdf(output_path):
    _register_fonts()
    styles = _styles()

    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=20*mm, bottomMargin=20*mm,
    )

    story = []
    story.append(_build_contact_table(styles))
    story.append(Spacer(1, 6))
    story.append(Paragraph("PORTFOLIO COMPLETO", styles["section_title"]))
    story.append(_hr())

    # Primero las historias; al final, los proyectos que no están en ninguna.
    # Una historia sin proyectos vinculados no tiene nada que mostrar y se omite.
    # get_all() no trae etiquetas, evidencias ni lecciones: se carga cada ficha completa
    projects = [ProjectRepository.get_by_id(p.id) for p in ProjectRepository.get_all()]
    by_id = {p.id: p for p in projects}
    first_seen = {}
    sections = []
    for st in StoryRepository.get_all():
        section = _build_story_section(st, by_id, first_seen, styles)
        if section:
            sections.append(section)

    ungrouped = [p for p in projects if p.id not in first_seen]
    for i, project in enumerate(ungrouped):
        section = _build_project_section(project, styles)
        if i == 0 and first_seen:
            section = [Paragraph("Otros proyectos", styles["story_title"]), _hr()] + section
        sections.append(section)

    for i, section in enumerate(sections):
        if i > 0:
            story.append(PageBreak())
        story.extend(section)

    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(TEXT_DIM)
        canvas.drawCentredString(A4[0] / 2, 12*mm,
                                  f"Generado por PROfolio — Página {doc.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    return True
