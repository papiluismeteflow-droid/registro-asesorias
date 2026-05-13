# ── Color tokens ─────────────────────────────────────────────────────────────
BG_DARKEST = '#0A0A0B'
BG_DARK    = '#141416'
BG_MEDIUM  = '#1C1C1E'
BG_LIGHT   = '#2C2C2E'
TEXT       = '#E2E2E3'
MUTED      = '#8E8E93'
ACCENT     = '#C5A059'
ACCENT2    = '#D4B06A'
BORDER     = '#2C2C2E'
RED        = '#ff4444'
GREEN      = '#34c759'

GLOBAL_STYLESHEET = f"""
/* ── Base ── */
QMainWindow {{
    background-color: {BG_DARKEST};
}}
QWidget {{
    background-color: transparent;
    color: {TEXT};
    font-family: Arial, "Helvetica Neue";
    font-size: 13px;
}}
QScrollArea {{
    border: none;
    background: transparent;
}}
QScrollArea > QWidget > QWidget {{
    background: transparent;
}}

/* ── Scrollbars ── */
QScrollBar:vertical {{
    background: {BG_DARK};
    width: 6px;
    border-radius: 3px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {BG_LIGHT};
    border-radius: 3px;
    min-height: 30px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: none;
    height: 0;
}}
QScrollBar:horizontal {{
    background: {BG_DARK};
    height: 6px;
    border-radius: 3px;
    margin: 0;
}}
QScrollBar::handle:horizontal {{
    background: {BG_LIGHT};
    border-radius: 3px;
    min-width: 30px;
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
    background: none;
    width: 0;
}}

/* ── Text inputs ── */
QLineEdit, QTextEdit, QPlainTextEdit {{
    background-color: {BG_MEDIUM};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 8px 10px;
    color: {TEXT};
    font-size: 13px;
    selection-background-color: {ACCENT};
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
    border-color: {ACCENT};
    outline: none;
}}
QLineEdit:disabled, QTextEdit:disabled {{
    color: {MUTED};
    background-color: {BG_DARK};
}}

/* ── ComboBox ── */
QComboBox {{
    background-color: {BG_MEDIUM};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 8px 10px;
    color: {TEXT};
    font-size: 13px;
    min-height: 20px;
}}
QComboBox:focus {{ border-color: {ACCENT}; }}
QComboBox::drop-down {{
    border: none;
    width: 24px;
    subcontrol-origin: padding;
    subcontrol-position: right center;
}}
QComboBox::down-arrow {{
    width: 0;
    height: 0;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {MUTED};
    margin-right: 8px;
}}
QComboBox QAbstractItemView {{
    background: {BG_DARK};
    border: 1px solid {BORDER};
    border-radius: 6px;
    color: {TEXT};
    selection-background-color: {BG_MEDIUM};
    selection-color: {TEXT};
    outline: none;
    padding: 4px;
}}

/* ── Buttons ── */
QPushButton {{
    background-color: {BG_MEDIUM};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 8px 16px;
    color: {TEXT};
    font-size: 12px;
    font-weight: 600;
    min-height: 16px;
}}
QPushButton:hover {{ background-color: {BG_LIGHT}; }}
QPushButton:pressed {{ background-color: {ACCENT}; color: black; }}

QPushButton#primaryBtn {{
    background-color: {ACCENT};
    border: none;
    color: black;
    font-weight: 700;
    padding: 11px 32px;
    font-size: 13px;
    border-radius: 6px;
}}
QPushButton#primaryBtn:hover {{ background-color: {ACCENT2}; }}
QPushButton#primaryBtn:pressed {{ background-color: #A8893B; }}

QPushButton#primaryBtnSuccess {{
    background-color: {GREEN};
    border: none;
    color: white;
    font-weight: 700;
    padding: 11px 32px;
    font-size: 13px;
    border-radius: 6px;
}}

QPushButton#ghostBtn {{
    background: transparent;
    border: 1px solid {BORDER};
    color: {TEXT};
    padding: 8px 16px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
}}
QPushButton#ghostBtn:hover {{ border-color: {MUTED}; }}

QPushButton#deleteBtn {{
    background: transparent;
    border: none;
    color: {MUTED};
    padding: 4px 6px;
    font-size: 16px;
    border-radius: 4px;
    min-width: 24px;
    max-width: 24px;
    min-height: 24px;
    max-height: 24px;
}}
QPushButton#deleteBtn:hover {{ color: {RED}; background: rgba(255,68,68,0.1); }}

QPushButton#tabBtn {{
    background: transparent;
    border: none;
    border-radius: 6px;
    color: {MUTED};
    padding: 8px 18px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.5px;
}}
QPushButton#tabBtn:hover {{ color: {TEXT}; background: rgba(255,255,255,0.05); }}

QPushButton#tabBtnActive {{
    background-color: {ACCENT};
    border: none;
    border-radius: 6px;
    color: black;
    padding: 8px 18px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.5px;
}}

QPushButton#toggleOff {{
    background: transparent;
    border: none;
    border-radius: 4px;
    color: {MUTED};
    padding: 6px 14px;
    font-size: 11px;
    font-weight: 600;
    min-height: 12px;
}}
QPushButton#toggleOff:hover {{ color: {TEXT}; }}

QPushButton#toggleOn {{
    background-color: {ACCENT};
    border: none;
    border-radius: 4px;
    color: black;
    padding: 6px 14px;
    font-size: 11px;
    font-weight: 700;
    min-height: 12px;
}}

QPushButton#noAplicaOff {{
    background: transparent;
    border: 1px solid {BORDER};
    border-radius: 5px;
    color: {MUTED};
    padding: 4px 10px;
    font-size: 10px;
    font-weight: 600;
}}
QPushButton#noAplicaOff:hover {{ border-color: {MUTED}; color: {TEXT}; }}

QPushButton#noAplicaOn {{
    background-color: {ACCENT};
    border: 1px solid {ACCENT};
    border-radius: 5px;
    color: black;
    padding: 4px 10px;
    font-size: 10px;
    font-weight: 700;
}}

QPushButton#etapaChipBtn {{
    background: transparent;
    border: 1px solid {BORDER};
    border-radius: 10px;
    color: {MUTED};
    padding: 2px 8px;
    font-size: 9px;
    font-weight: 600;
    min-height: 8px;
}}
QPushButton#etapaChipBtn:hover {{
    color: {TEXT};
    border-color: {MUTED};
}}

QPushButton#newClientBtn {{
    background-color: {ACCENT};
    border: none;
    color: black;
    font-weight: 700;
    padding: 10px 0;
    font-size: 13px;
    border-radius: 6px;
}}
QPushButton#newClientBtn:hover {{ background-color: {ACCENT2}; }}

/* ── Labels ── */
QLabel#accentTitle {{
    color: {ACCENT};
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}}
QLabel#fieldLabel {{
    color: {MUTED};
    font-size: 11px;
    font-weight: 600;
}}
QLabel#statValue {{
    color: {TEXT};
    font-size: 26px;
    font-weight: 700;
}}
QLabel#statValueAccent {{
    color: {ACCENT};
    font-size: 26px;
    font-weight: 700;
}}
QLabel#statValueRed {{
    color: {RED};
    font-size: 26px;
    font-weight: 700;
}}
QLabel#statLabel {{
    color: {MUTED};
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1px;
}}

/* ── Frames / Cards ── */
QFrame#card {{
    background-color: {BG_DARK};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
QFrame#statBox {{
    background-color: {BG_DARK};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}
QFrame#statBoxAlert {{
    background-color: {BG_DARK};
    border: 1px solid rgba(255,68,68,0.4);
    border-radius: 12px;
}}
QFrame#sidebar {{
    background-color: {BG_DARK};
    border-right: 1px solid {BORDER};
    border-radius: 0;
}}
QFrame#sidebarHeader {{
    background-color: {BG_DARKEST};
    border-bottom: 1px solid {BORDER};
}}
QFrame#mainHeader {{
    background-color: {BG_DARKEST};
    border-bottom: 1px solid {BORDER};
}}
QFrame#tabContainer {{
    background-color: {BG_DARK};
    border: 1px solid {BORDER};
    border-radius: 8px;
}}
QFrame#kanbanColHeader {{
    border-radius: 8px;
    padding: 4px 8px;
}}
QFrame#clientCardNormal {{
    background-color: {BG_DARK};
    border: 1px solid {BORDER};
    border-radius: 10px;
}}
QFrame#clientCardNormal:hover {{
    border-color: rgba(197,160,89,0.5);
}}
QFrame#clientCardActive {{
    background-color: {BG_MEDIUM};
    border: 1px solid {ACCENT};
    border-radius: 10px;
}}
QFrame#audienciaCard {{
    background-color: {BG_DARKEST};
    border: 1px solid {BORDER};
    border-radius: 8px;
}}
QFrame#audienciaCardDisabled {{
    background-color: {BG_DARKEST};
    border: 1px solid rgba(44,44,46,0.4);
    border-radius: 8px;
}}
QFrame#hLine {{
    background-color: {BORDER};
    border: none;
    max-height: 1px;
    min-height: 1px;
}}
QFrame#noAplicaPlaceholder {{
    background-color: rgba(28,28,30,0.5);
    border: 1px solid rgba(44,44,46,0.4);
    border-radius: 6px;
}}

/* ── Table ── */
QTableWidget {{
    background-color: {BG_DARK};
    border: 1px solid {BORDER};
    border-radius: 0;
    gridline-color: {BORDER};
    color: {TEXT};
    font-size: 12px;
    selection-background-color: {BG_MEDIUM};
}}
QTableWidget::item {{
    border: none;
    padding: 2px 4px;
}}
QTableWidget::item:selected {{
    background-color: {BG_MEDIUM};
    color: {TEXT};
}}
QHeaderView::section {{
    background-color: {BG_DARKEST};
    color: {MUTED};
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    padding: 8px 10px;
    border: none;
    border-bottom: 1px solid {BORDER};
    border-right: 1px solid {BORDER};
    letter-spacing: 0.5px;
}}
QHeaderView::section:last {{ border-right: none; }}
QTableWidget QLineEdit {{
    background: transparent;
    border: none;
    border-radius: 0;
    padding: 4px 6px;
    color: {TEXT};
    font-size: 12px;
}}
QTableWidget QLineEdit:focus {{
    background: {BG_MEDIUM};
    border-radius: 4px;
}}
QTableWidget QComboBox {{
    background: transparent;
    border: none;
    border-radius: 0;
    padding: 4px 6px;
    color: {TEXT};
    font-size: 12px;
    min-height: 0;
}}
QTableWidget QComboBox:focus {{
    background: {BG_MEDIUM};
    border-radius: 4px;
}}

/* ── Search field (sidebar) ── */
QLineEdit#searchField {{
    background-color: {BG_DARKEST};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 7px 10px;
    color: {TEXT};
    font-size: 12px;
}}
QLineEdit#searchField:focus {{ border-color: {ACCENT}; }}
"""
