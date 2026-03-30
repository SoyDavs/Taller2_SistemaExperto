"""
PALETA DE COLORES Y ESTILOS
"""

# Colores principales (tema oscuro premium)
BG_DARK      = "#0d1117"
BG_PANEL     = "#161b22"
BG_CARD      = "#1c2128"
BG_INPUT     = "#21262d"
BG_HOVER     = "#2d333b"

ACCENT_GREEN  = "#3fb950"
ACCENT_BLUE   = "#58a6ff"
ACCENT_PURPLE = "#bc8cff"
ACCENT_ORANGE = "#f78166"
ACCENT_YELLOW = "#e3b341"
ACCENT_CYAN   = "#39d353"

TEXT_PRIMARY   = "#e6edf3"
TEXT_SECONDARY = "#8b949e"
TEXT_MUTED     = "#484f58"

BORDER_COLOR   = "#30363d"
BORDER_ACTIVE  = "#58a6ff"

# Colores semánticos para la traza
COLOR_FIRED    = "#3fb950"   # Verde → regla disparada
COLOR_PARTIAL  = "#e3b341"   # Amarillo → parcialmente cumplida
COLOR_SKIPPED  = "#484f58"   # Gris → omitida
COLOR_CHECKING = "#58a6ff"   # Azul → verificando
COLOR_NEW_FACT = "#bc8cff"   # Morado → nuevo hecho
COLOR_FAILED   = "#f78166"   # Rojo → fallida (BC)
COLOR_PROVEN   = "#3fb950"   # Verde → probado (BC)
COLOR_RULE_BC  = "#58a6ff"   # Azul → regla intentada (BC)
COLOR_FACT_BC  = "#e3b341"   # Amarillo → hecho conocido (BC)

# Fuentes
FONT_MAIN   = "Segoe UI"
FONT_MONO   = "Consolas"
FONT_TITLE  = "Segoe UI"

# Stylesheet global
GLOBAL_QSS = f"""
QWidget {{
    background-color: {BG_DARK};
    color: {TEXT_PRIMARY};
    font-family: {FONT_MAIN};
    font-size: 13px;
}}

QFrame#panel {{
    background-color: {BG_PANEL};
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
}}

QLabel#title {{
    font-size: 22px;
    font-weight: bold;
    color: {TEXT_PRIMARY};
}}

QLabel#subtitle {{
    font-size: 14px;
    color: {TEXT_SECONDARY};
}}

QLabel#section_title {{
    font-size: 12px;
    font-weight: bold;
    color: {TEXT_SECONDARY};
    text-transform: uppercase;
    letter-spacing: 1px;
}}

QLabel#field_label {{
    font-size: 12px;
    color: {TEXT_SECONDARY};
    padding-top: 4px;
}}

QComboBox {{
    background-color: {BG_INPUT};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    padding: 6px 10px;
    color: {TEXT_PRIMARY};
    font-size: 12px;
    min-height: 28px;
}}

QComboBox:hover {{
    border-color: {BORDER_ACTIVE};
}}

QComboBox:focus {{
    border-color: {ACCENT_BLUE};
    background-color: {BG_HOVER};
}}

QComboBox::drop-down {{
    border: none;
    width: 24px;
}}

QComboBox QAbstractItemView {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_COLOR};
    selection-background-color: {BG_HOVER};
    color: {TEXT_PRIMARY};
    outline: none;
}}

QPushButton#btn_primary {{
    background-color: {ACCENT_BLUE};
    color: #000000;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 14px;
    font-weight: bold;
    min-height: 40px;
}}

QPushButton#btn_primary:hover {{
    background-color: #79b8ff;
}}

QPushButton#btn_primary:pressed {{
    background-color: #388bfd;
}}

QPushButton#btn_secondary {{
    background-color: {BG_INPUT};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 13px;
    min-height: 36px;
}}

QPushButton#btn_secondary:hover {{
    background-color: {BG_HOVER};
    border-color: {BORDER_ACTIVE};
}}

QPushButton#btn_danger {{
    background-color: #da3633;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 13px;
    min-height: 36px;
}}

QPushButton#btn_danger:hover {{
    background-color: #f85149;
}}

QScrollArea {{
    border: none;
    background-color: transparent;
}}

QScrollBar:vertical {{
    background-color: {BG_PANEL};
    width: 8px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical {{
    background-color: {TEXT_MUTED};
    border-radius: 4px;
    min-height: 20px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {TEXT_SECONDARY};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    border: none;
    background: none;
}}

QTextEdit {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    color: {TEXT_PRIMARY};
    font-family: {FONT_MONO};
    font-size: 11px;
    padding: 4px;
}}

QListWidget {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    color: {TEXT_PRIMARY};
    font-family: {FONT_MONO};
    font-size: 11px;
    outline: none;
}}

QListWidget::item {{
    padding: 3px 6px;
    border-radius: 3px;
}}

QListWidget::item:selected {{
    background-color: {BG_HOVER};
}}

QTabWidget::pane {{
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    background-color: {BG_CARD};
}}

QTabBar::tab {{
    background-color: {BG_INPUT};
    color: {TEXT_SECONDARY};
    border: 1px solid {BORDER_COLOR};
    border-bottom: none;
    padding: 8px 16px;
    border-radius: 6px 6px 0 0;
    margin-right: 2px;
    font-size: 12px;
}}

QTabBar::tab:selected {{
    background-color: {BG_CARD};
    color: {TEXT_PRIMARY};
    font-weight: bold;
    border-color: {BORDER_ACTIVE};
}}

QTabBar::tab:hover {{
    background-color: {BG_HOVER};
    color: {TEXT_PRIMARY};
}}

QProgressBar {{
    background-color: {BG_INPUT};
    border: 1px solid {BORDER_COLOR};
    border-radius: 4px;
    height: 6px;
    text-align: center;
    color: transparent;
}}

QProgressBar::chunk {{
    background-color: {ACCENT_GREEN};
    border-radius: 4px;
}}

QTreeWidget {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    color: {TEXT_PRIMARY};
    font-size: 12px;
    outline: none;
}}

QTreeWidget::item {{
    padding: 3px 4px;
}}

QTreeWidget::item:selected {{
    background-color: {BG_HOVER};
    color: {TEXT_PRIMARY};
}}

QTreeWidget::branch {{
    background: transparent;
}}

QSplitter::handle {{
    background-color: {BORDER_COLOR};
    width: 2px;
}}

QGroupBox {{
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    margin-top: 8px;
    padding-top: 6px;
    font-size: 12px;
    color: {TEXT_SECONDARY};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 4px;
    left: 10px;
    color: {TEXT_SECONDARY};
}}

QSlider::groove:horizontal {{
    border: none;
    height: 4px;
    background-color: {BG_INPUT};
    border-radius: 2px;
}}

QSlider::handle:horizontal {{
    background-color: {ACCENT_BLUE};
    border: none;
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 7px;
}}

QSlider::sub-page:horizontal {{
    background-color: {ACCENT_BLUE};
    border-radius: 2px;
}}
"""
