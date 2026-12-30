MAIN_STYLESHEET = """
/* ─── BASE — Manrope for all general text ─────────────── */
QWidget {
    background-color: #0F0F10;
    color: #E7ECEF;
    font-family: "Manrope", "Segoe UI", sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #0F0F10;
}

QScrollBar:vertical {
    background: #0F0F10;
    width: 6px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #2A2A2E;
    border-radius: 3px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: #ED5D5C; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal {
    background: #0F0F10;
    height: 6px;
}
QScrollBar::handle:horizontal {
    background: #2A2A2E;
    border-radius: 3px;
}
QScrollBar::handle:horizontal:hover { background: #ED5D5C; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

#sidebar {
    background-color: #0A0A0B;
    border-right: 1px solid #1A1A1E;
    min-width: 220px;
    max-width: 220px;
}

/* ─── Hairline separator ─────────────────────────────── */
#hairline {
    background: #1E1E22;
    border: none;
    max-height: 2px;
}

#nav_btn {
    background: transparent;
    color: #6B6B73;
    border: none;
    border-radius: 8px;
    padding: 10px 16px;
    text-align: left;
    font-size: 13px;
    font-weight: 500;
}
#nav_btn:hover {
    background: #1A1A1E;
    color: #E7ECEF;
}
#nav_btn[active="true"] {
    background: #1E1E22;
    color: #ED5D5C;
    border-left: 3px solid #ED5D5C;
}

#content_area {
    background-color: #0F0F10;
}

/* ─── Project Card (dashboard grid) ──────────────────── */
#project_card {
    background-color: #141418;
    border: 1px solid #1E1E22;
    border-radius: 12px;
    padding: 0;
}
#project_card:hover {
    border: 1px solid #ED5D5C66;
    background-color: #16161A;
}

#project_card_featured {
    background-color: #141418;
    border: 2px solid #ED5D5C55;
    border-radius: 12px;
    padding: 0;
}
#project_card_featured:hover {
    border: 2px solid #ED5D5CBB;
    background-color: #16161A;
}

/* ─── Story steps (Historias) ────────────────────────── */
#story_step {
    background-color: #1A1A1E;
    border: 1px solid #2A2A2E;
    border-radius: 10px;
}
#story_step:hover { border: 1px solid #ED5D5C; }
#story_step_empty {
    background-color: transparent;
    border: 1px dashed #3A3A42;
    border-radius: 10px;
}
#story_step_empty:hover { border: 1px dashed #4AAEB0; }

/* ─── Detail Cards ───────────────────────────────────── */
#detail_card {
    background-color: #141418;
    border: 1px solid #1E1E22;
    border-radius: 12px;
    padding: 20px;
}
#detail_card:hover {
    border: 1px solid #ED5D5C33;
}

/* ─── Labels — fondo transparente por defecto ────────── */
QLabel {
    background: transparent;
}

/* ─── Labels ─────────────────────────────────────────── */
/* ─── GENERAL SANS — Hero, títulos, destacados ────────── */
#heading_label {
    background: transparent;
    font-family: "General Sans", "Manrope", sans-serif;
    font-size: 22px;
    font-weight: 700;
    color: #E7ECEF;
    letter-spacing: -0.5px;
}
#section_label {
    font-family: "General Sans", "Manrope", sans-serif;
    font-size: 11px;
    font-weight: 600;
    color: #6B6B73;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}
#detail_title_yellow {
    font-family: "General Sans", "Manrope", sans-serif;
    font-size: 11px;
    font-weight: 700;
    color: #E8C547;
    letter-spacing: 1px;
    text-transform: uppercase;
}
#detail_title_teal {
    font-family: "General Sans", "Manrope", sans-serif;
    font-size: 11px;
    font-weight: 700;
    color: #0F7173;
    letter-spacing: 1px;
    text-transform: uppercase;
}
#detail_title_coral {
    font-family: "General Sans", "Manrope", sans-serif;
    font-size: 11px;
    font-weight: 700;
    color: #ED5D5C;
    letter-spacing: 1px;
    text-transform: uppercase;
}
#muted_label {
    color: #6B6B73;
    font-size: 12px;
}
#value_label {
    color: #E7ECEF;
    font-size: 13px;
}

/* ─── Inputs ─────────────────────────────────────────── */
QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #141418;
    border: 1px solid #2A2A2E;
    border-radius: 8px;
    padding: 8px 12px;
    color: #E7ECEF;
    font-size: 13px;
    selection-background-color: #ED5D5C;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border: 1px solid #ED5D5C;
    background-color: #161619;
}
QLineEdit::placeholder { color: #6B6B73; }

/* ─── ComboBox ───────────────────────────────────────── */
QComboBox {
    background-color: #141418;
    border: 1px solid #2A2A2E;
    border-radius: 8px;
    padding: 7px 12px;
    color: #E7ECEF;
    font-size: 13px;
    min-width: 160px;
}
QComboBox:focus, QComboBox:on {
    border: 1px solid #ED5D5C;
}
QComboBox::drop-down {
    border: none;
    width: 28px;
}
QComboBox::down-arrow {
    width: 10px;
    height: 10px;
    border-left: 2px solid #6B6B73;
    border-bottom: 2px solid #6B6B73;
    transform: rotate(-45deg);
    margin-right: 8px;
}
QComboBox QAbstractItemView {
    background-color: #1A1A1E;
    border: 1px solid #2A2A2E;
    border-radius: 8px;
    color: #E7ECEF;
    selection-background-color: #ED5D5C;
    selection-color: #0F0F10;
    padding: 4px;
}

/* ─── Buttons ──────────────────────────────────────────── */
QPushButton {
    background-color: #5A5A5E;
    color: #FFFFFF;
    border: 1px solid #6A6A72;
    border-radius: 8px;
    padding: 7px 18px;
    font-size: 13px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #C94A4A;
    border-color: #C94A4A;
    color: #FFFFFF;
}
QPushButton:pressed { background-color: #A83A3A; }

#default_btn {
    background-color: #5A5A5E;
    color: #FFFFFF;
    border: 1px solid #6A6A72;
    border-radius: 8px;
    padding: 7px 18px;
    font-size: 13px;
    font-weight: 600;
}
#default_btn:hover {
    background-color: #C94A4A;
    border-color: #C94A4A;
    color: #FFFFFF;
}
#default_btn:pressed { background-color: #A83A3A; }

#danger_btn {
    background-color: transparent;
    color: #ED5D5C;
    border: 1px solid #ED5D5C;
    border-radius: 8px;
    padding: 7px 16px;
    font-size: 12px;
    font-weight: 500;
}
#danger_btn:hover {
    background-color: #ED5D5C;
    color: #0F0F10;
}

#icon_btn {
    background: transparent;
    border: none;
    color: #6B6B73;
    padding: 4px;
    border-radius: 4px;
}
#icon_btn:hover { color: #E7ECEF; background: #1E1E22; }

/* ─── Tag Chips ────────────────────────────────────────── */
#tag_chip {
    background-color: #1E1E22;
    color: #D9D9DD;
    border: 1px solid #2A2A2E;
    border-radius: 20px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 500;
}
#tag_chip_coral {
    background-color: #2A1515;
    color: #F6A3A3;
    border: 1px solid #3A2020;
    border-radius: 20px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 500;
}
#tag_chip_teal {
    background-color: #0A1E1E;
    color: #4AAEB0;
    border: 1px solid #0F3030;
    border-radius: 20px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 500;
}

/* ─── Status Badge ─────────────────────────────────────── */
#status_badge {
    border-radius: 12px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 600;
}

/* ─── Separator ────────────────────────────────────────── */
QFrame[frameShape="4"] {
    color: #1E1E22;
    background: #1E1E22;
    max-height: 1px;
    border: none;
}
QFrame[frameShape="5"] {
    color: #1E1E22;
    background: #1E1E22;
    max-width: 1px;
    border: none;
}

/* ─── Checkbox ─────────────────────────────────────────── */
QCheckBox {
    color: #D9D9DD;
    font-size: 13px;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #2A2A2E;
    background: #141418;
}
QCheckBox::indicator:checked {
    background-color: #ED5D5C;
    border-color: #ED5D5C;
    image: none;
}
QCheckBox::indicator:hover { border-color: #ED5D5C; }

QSplitter::handle { background: #1E1E22; width: 1px; height: 1px; }

QMessageBox { background: #141418; }
QMessageBox QPushButton {
    background: #ED5D5C;
    color: #FFFFFF;
    border: none;
    border-radius: 6px;
    padding: 6px 18px;
    font-weight: 600;
}
QMessageBox QPushButton:hover { background: #C94A4A; }

QDialog { background: #0F0F10; }

QTabWidget::pane {
    border: 1px solid #1E1E22;
    border-radius: 0 0 8px 8px;
    background: #141418;
    top: -1px;
}
QTabBar::tab {
    background: transparent;
    color: #6B6B73;
    border: none;
    border-bottom: 2px solid transparent;
    padding: 9px 18px;
    font-size: 12px;
    font-weight: 500;
}
QTabBar::tab:selected {
    color: #ED5D5C;
    border-bottom: 2px solid #ED5D5C;
}
QTabBar::tab:hover {
    color: #D9D9DD;
}

QToolTip {
    background: #1E1E22;
    color: #E7ECEF;
    border: 1px solid #2A2A2E;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}

/* ─── Search bar ───────────────────────────────────────── */
#search_input {
    background-color: #141418;
    border: 1px solid #2A2A2E;
    border-radius: 20px;
    padding: 7px 16px;
    color: #E7ECEF;
    font-size: 13px;
}
#search_input:focus { border-color: #ED5D5C; }


/* ─── KPI Card ─────────────────────────────────────────── */
#kpi_card {
    background: #141418;
    border: 1px solid #1E1E22;
    border-radius: 12px;
    padding: 0;
}
/* ─── MONONOKI — KPIs, métricas, texto técnico ────────── */
#kpi_value {
    font-family: "Mononoki Nerd Font Mono", "Courier New", monospace;
    font-size: 32px;
    font-weight: 700;
    color: #ED5D5C;
    letter-spacing: -1px;
}
#kpi_label {
    font-family: "Mononoki Nerd Font Mono", "Courier New", monospace;
    font-size: 11px;
    color: #6B6B73;
    font-weight: 500;
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* ─── Sidebar Stats ──────────────────────────────────── */
#sidebar_stat_value {
    font-family: "Mononoki Nerd Font Mono", "Courier New", monospace;
    font-size: 16px;
    font-weight: 700;
    color: #0F7173;
}
#sidebar_stat_label {
    font-family: "Mononoki Nerd Font Mono", "Courier New", monospace;
    font-size: 10px;
    color: #6B6B73;
    font-weight: 500;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

/* ─── Primary Button (coral fill) ───────────────────── */
#primary_btn {
    background-color: #ED5D5C;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 7px 18px;
    font-size: 13px;
    font-weight: 600;
}
#primary_btn:hover {
    background-color: #C94A4A;
    border: none;
}
#primary_btn:pressed {
    background-color: #A83A3A;
}

/* ─── Hero Project Title (detail view) ──────────────── */
#hero_project_title {
    font-family: "General Sans", "Manrope", sans-serif;
    font-size: 28px;
    font-weight: 700;
    color: #ED5D5C;
    letter-spacing: -0.5px;
    background: transparent;
}

/* ─── Hero Summary (detail view) ────────────────────── */
#hero_summary {
    font-size: 13px;
    color: #8B8B93;
    background: transparent;
}

"""
