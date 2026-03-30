"""
PANEL DE RESULTADOS (Result Panel)
=====================================
Muestra el árbol taxonómico completo del animal identificado,
los hechos iniciales, los hechos inferidos y las reglas activadas.
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QTreeWidget, QTreeWidgetItem, QScrollArea,
    QTextEdit, QTabWidget, QListWidget, QListWidgetItem,
    QPushButton
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor, QBrush, QIcon

from gui.styles import (
    BG_CARD, BG_PANEL, TEXT_PRIMARY, TEXT_SECONDARY,
    ACCENT_GREEN, ACCENT_BLUE, ACCENT_PURPLE, ACCENT_YELLOW,
    ACCENT_ORANGE, COLOR_FIRED, COLOR_NEW_FACT, BORDER_COLOR,
    FONT_MONO, TEXT_MUTED
)


# Jerarquía taxonómica completa para la presentación
TAXO_ORDER = [
    ("reino",    "🌍", "Reino"),
    ("filo",     "🔬", "Filo"),
    ("subfilo",  "🦴", "Subfilo"),
    ("clase",    "📚", "Clase"),
    ("subclase", "📖", "Subclase"),
    ("orden",    "📋", "Orden"),
    ("suborden", "📄", "Suborden"),
    ("familia",  "🏷️",  "Familia"),
    ("especie_representativa", "🦁", "Especie(s) representativa(s)"),
    ("especie", "✨", "Especie / Variedad")
]

# Colores por clase para el badge
CLASS_COLORS = {
    "Mammalia":       "#bc8cff",
    "Aves":           "#39d353",
    "Reptilia":       "#f78166",
    "Amphibia":       "#3fb950",
    "Actinopterygii": "#58a6ff",
    "Chondrichthyes": "#58a6ff",
    "Insecta":        "#e3b341",
    "Arachnida":      "#f78166",
    "Malacostraca":   "#58a6ff",
    "Cephalopoda":    "#bc8cff",
    "Gastropoda":     "#e3b341",
    "Myriapoda":      "#f78166",
}

CLASS_ICONS = {
    "Mammalia":       "🦁",
    "Aves":           "🦅",
    "Reptilia":       "🦎",
    "Amphibia":       "🐸",
    "Actinopterygii": "🐟",
    "Chondrichthyes": "🦈",
    "Insecta":        "🦋",
    "Arachnida":      "🕷️",
    "Malacostraca":   "🦀",
    "Cephalopoda":    "🐙",
    "Gastropoda":     "🐌",
    "Myriapoda":      "🐛",
}


class TaxonomyTreeWidget(QTreeWidget):
    """Árbol taxonómico animado."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setHeaderHidden(True)
        self.setStyleSheet(f"""
            QTreeWidget {{
                background-color: {BG_CARD};
                border: none;
                font-family: Segoe UI;
                font-size: 13px;
            }}
            QTreeWidget::item {{
                padding: 5px 4px;
                border-radius: 4px;
            }}
            QTreeWidget::item:selected {{
                background-color: #2d333b;
            }}
        """)
        self.setIndentation(20)
        self.setAnimated(True)

    def build_tree(self, result: dict):
        """Construye el árbol taxonómico a partir del resultado."""
        self.clear()

        # Nodo raíz: Reino Animalia
        root = QTreeWidgetItem(self)
        root.setText(0, "🌍  Reino: Animalia")
        root.setFont(0, QFont("Segoe UI", 13, QFont.Bold))
        root.setForeground(0, QBrush(QColor(ACCENT_BLUE)))
        root.setExpanded(True)

        parent_node = root
        for attr, icon, label in TAXO_ORDER:
            if attr == "reino":
                continue  # Ya está en el root
            val = result.get(attr)
            if not val:
                continue

            child = QTreeWidgetItem(parent_node)
            display = f"{icon}  {label}: {val}"
            child.setText(0, display)
            child.setExpanded(True)

            # Color especial para el nodo de clase
            if attr == "clase":
                color = CLASS_COLORS.get(val, ACCENT_PURPLE)
                child.setForeground(0, QBrush(QColor(color)))
                child.setFont(0, QFont("Segoe UI", 12, QFont.Bold))
            elif attr == "especie_representativa":
                child.setForeground(0, QBrush(QColor(ACCENT_GREEN)))
                child.setFont(0, QFont("Segoe UI", 12, QFont.Bold))
            else:
                child.setForeground(0, QBrush(QColor(TEXT_PRIMARY)))
                child.setFont(0, QFont("Segoe UI", 11))

            parent_node = child

        self.expandAll()


class ResultPanel(QWidget):
    """
    Panel derecho con la clasificación taxonómica completa y detalle
    de hechos iniciales, hechos inferidos y reglas activadas.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # ── Título ────────────────────────────────────────────────────────
        header = QFrame()
        header.setObjectName("panel")
        h_layout = QVBoxLayout(header)
        h_layout.setContentsMargins(14, 10, 14, 10)

        title_row = QHBoxLayout()
        title = QLabel("🏆  Clasificación Taxonómica")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet(f"color: {TEXT_PRIMARY};")
        title_row.addWidget(title)
        title_row.addStretch()

        self.badge_lbl = QLabel("")
        self.badge_lbl.setStyleSheet(
            f"font-size: 22px; padding: 2px 8px;")
        title_row.addWidget(self.badge_lbl)
        h_layout.addLayout(title_row)

        # Badge del animal identificado
        self.class_badge = QLabel("Resultado aparecerá aquí…")
        self.class_badge.setStyleSheet(
            f"color: {TEXT_SECONDARY}; font-size: 12px;")
        self.class_badge.setWordWrap(True)
        h_layout.addWidget(self.class_badge)

        layout.addWidget(header)

        # ── Árbol taxonómico ───────────────────────────────────────────────
        tree_frame = QFrame()
        tree_frame.setObjectName("panel")
        tree_layout = QVBoxLayout(tree_frame)
        tree_layout.setContentsMargins(10, 10, 10, 10)

        tree_title = QLabel("Árbol Taxonómico")
        tree_title.setObjectName("section_title")
        tree_layout.addWidget(tree_title)

        self.tree = TaxonomyTreeWidget()
        self.tree.setMinimumHeight(220)
        tree_layout.addWidget(self.tree)

        layout.addWidget(tree_frame)

        # ── Tabs: Hechos iniciales / Hechos inferidos / Reglas ─────────────
        self.tabs = QTabWidget()

        # Tab 1: Hechos iniciales (usuario)
        self.user_facts_list = self._make_list()
        tab1 = QWidget()
        t1l = QVBoxLayout(tab1)
        t1l.setContentsMargins(4, 4, 4, 4)
        t1l.addWidget(self.user_facts_list)
        self.tabs.addTab(tab1, "📌 Hechos Iniciales")

        # Tab 2: Hechos inferidos
        self.inf_facts_list = self._make_list()
        tab2 = QWidget()
        t2l = QVBoxLayout(tab2)
        t2l.setContentsMargins(4, 4, 4, 4)
        t2l.addWidget(self.inf_facts_list)
        self.tabs.addTab(tab2, "⚡ Hechos Inferidos")

        # Tab 3: Reglas activadas
        self.rules_list = self._make_list()
        tab3 = QWidget()
        t3l = QVBoxLayout(tab3)
        t3l.setContentsMargins(4, 4, 4, 4)
        t3l.addWidget(self.rules_list)
        self.tabs.addTab(tab3, "📋 Reglas Activadas")

        layout.addWidget(self.tabs, 1)

        # ── Nota al pie ─────────────────────────────────────────────────────
        self.note_lbl = QLabel("")
        self.note_lbl.setStyleSheet(
            f"color: {TEXT_MUTED}; font-size: 10px; padding: 2px 6px;")
        self.note_lbl.setWordWrap(True)
        layout.addWidget(self.note_lbl)

    def _make_list(self) -> QListWidget:
        lw = QListWidget()
        lw.setFont(QFont(FONT_MONO, 10))
        lw.setSpacing(1)
        return lw

    def _list_item(self, text: str, color: str,
                   bold: bool = False) -> QListWidgetItem:
        item = QListWidgetItem(text)
        item.setForeground(QBrush(QColor(color)))
        font = QFont(FONT_MONO, 10)
        font.setBold(bold)
        item.setFont(font)
        item.setFlags(Qt.ItemIsEnabled)
        return item

    def update_result(self, result: dict, fact_base, fired_rules: list):
        """
        Actualiza el panel con los resultados de la inferencia.

        Args:
            result:       dict con clasificación taxonómica
            fact_base:    FactBase final (con hechos usuario + inferidos)
            fired_rules:  lista de Rule que se dispararon
        """
        # ── Badge y clase ─────────────────────────────────────────────────
        clase = result.get("clase", "")
        icon = CLASS_ICONS.get(clase, "🔬")
        self.badge_lbl.setText(icon)

        if clase:
            color = CLASS_COLORS.get(clase, ACCENT_PURPLE)
            especie = result.get("especie", result.get("especie_representativa", ""))
            orden = result.get("orden", "")
            familia = result.get("familia", "")
            parts = [f"Clase: {clase}"]
            if orden:
                parts.append(f"Orden: {orden}")
            if familia:
                parts.append(f"Familia: {familia}")
            if especie:
                parts.append(f"Especie: {especie}")
            self.class_badge.setText("  |  ".join(parts))
            self.class_badge.setStyleSheet(
                f"color: {color}; font-size: 12px; font-weight: bold;")
        else:
            self.class_badge.setText(
                "⚠ No se pudo clasificar con los datos proporcionados.")
            self.class_badge.setStyleSheet(
                f"color: {ACCENT_ORANGE}; font-size: 12px;")

        # ── Árbol taxonómico ──────────────────────────────────────────────
        self.tree.build_tree(result)

        # ── Tab 1: Hechos del usuario ─────────────────────────────────────
        self.user_facts_list.clear()
        for fact in fact_base.get_user_facts():
            self.user_facts_list.addItem(
                self._list_item(f"  📌  {fact.attribute}  =  '{fact.value}'",
                                ACCENT_YELLOW))

        # ── Tab 2: Hechos inferidos ────────────────────────────────────────
        self.inf_facts_list.clear()
        for fact in fact_base.get_inferred_facts():
            rule_id = (f" ← {fact.derived_from_rule.rule_id}"
                       if fact.derived_from_rule else "")
            self.inf_facts_list.addItem(
                self._list_item(
                    f"  ⚡  {fact.attribute}  =  '{fact.value}'{rule_id}",
                    COLOR_NEW_FACT))

        # ── Tab 3: Reglas activadas ────────────────────────────────────────
        self.rules_list.clear()
        for i, rule in enumerate(fired_rules, 1):
            # Cabecera
            self.rules_list.addItem(
                self._list_item(
                    f"  [{i}] {rule.rule_id}  —  {rule.name}",
                    COLOR_FIRED, bold=True))
            # Condiciones
            for cond in rule.conditions:
                self.rules_list.addItem(
                    self._list_item(
                        f"       SI  {cond}", ACCENT_YELLOW))
            # Conclusiones
            for conc in rule.conclusions:
                self.rules_list.addItem(
                    self._list_item(
                        f"       →   {conc}", COLOR_NEW_FACT))
            # Separador
            sep = QListWidgetItem("  " + "─" * 55)
            sep.setForeground(QBrush(QColor(BORDER_COLOR)))
            sep.setFlags(Qt.NoItemFlags)
            self.rules_list.addItem(sep)

        # ── Nota al pie ───────────────────────────────────────────────────
        n_user = len(fact_base.get_user_facts())
        n_inf  = len(fact_base.get_inferred_facts())
        n_rules = len(fired_rules)
        self.note_lbl.setText(
            f"Hechos iniciales: {n_user}  •  "
            f"Hechos inferidos: {n_inf}  •  "
            f"Reglas activadas: {n_rules}")

        # Activar la pestaña de hechos inferidos si hay resultados
        if n_inf > 0:
            self.tabs.setCurrentIndex(1)

    def clear(self):
        self.tree.clear()
        self.user_facts_list.clear()
        self.inf_facts_list.clear()
        self.rules_list.clear()
        self.badge_lbl.setText("")
        self.class_badge.setText("Resultado aparecerá aquí…")
        self.class_badge.setStyleSheet(f"color: {TEXT_SECONDARY};")
        self.note_lbl.setText("")
