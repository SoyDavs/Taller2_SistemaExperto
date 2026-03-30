"""
PANEL DE ENTRADA (Input Panel)
================================
Muestra todas las preguntas/características visibles a la vez.
El usuario selecciona valores en combos y luego lanza la inferencia.
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QScrollArea, QFrame, QPushButton,
    QGroupBox, QGridLayout
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

from gui.styles import (
    BG_PANEL, BG_CARD, TEXT_PRIMARY, TEXT_SECONDARY,
    ACCENT_BLUE, ACCENT_GREEN, BORDER_COLOR
)


# ─────────────────────────────────────────────────────────────────────────────
# Definición de todas las preguntas / características del animal
# ─────────────────────────────────────────────────────────────────────────────
QUESTIONS = [
    {
        "group": "🦴 Estructura Corporal",
        "fields": [
            {
                "attr": "columna_vertebral",
                "label": "¿Tiene columna vertebral?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Sí", "sí"),
                    ("No", "no"),
                ],
            },
            {
                "attr": "cubierta_corporal",
                "label": "¿Qué cubierta corporal tiene?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Pelaje / Pelo", "pelaje"),
                    ("Plumas", "plumas"),
                    ("Escamas", "escamas"),
                    ("Piel desnuda (sin escamas ni pelo)", "piel_desnuda"),
                    ("Exoesqueleto (artrópodos)", "exoesqueleto"),
                    ("Concha calcárea", "concha"),
                    ("Ninguna cubierta especial", "ninguna"),
                ],
            },
            {
                "attr": "cubierta_adicional",
                "label": "¿Tiene cubierta adicional?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Caparazón (tortuga)", "caparazón"),
                    ("Élitros (escarabajo)", "élitros"),
                    ("Ninguna", "ninguna"),
                ],
            },
        ],
    },
    {
        "group": "🌍 Hábitat y Ambiente",
        "fields": [
            {
                "attr": "habitat",
                "label": "¿Cuál es su hábitat principal?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Terrestre (tierra firme)", "terrestre"),
                    ("Acuático (vive en agua)", "acuático"),
                    ("Anfibio (tierra y agua)", "anfibio"),
                ],
            },
            {
                "attr": "ambiente_acuatico",
                "label": "Si vive en agua, ¿qué tipo?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Marino (océano / mar)", "marino"),
                    ("Agua dulce (río / lago)", "agua_dulce"),
                    ("No aplica", "no_aplica"),
                ],
            },
        ],
    },
    {
        "group": "🌡️ Fisiología",
        "fields": [
            {
                "attr": "temperatura",
                "label": "¿Cómo regula su temperatura?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Homeotermo / Sangre caliente (mamíferos, aves)", "homeotermo"),
                    ("Poiquilotermo / Sangre fría (reptiles, peces, insectos)", "poiquilotermo"),
                ],
            },
            {
                "attr": "respiracion",
                "label": "¿Cómo respira?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Pulmonar (pulmones)", "pulmonar"),
                    ("Branquial (branquias / agallas)", "branquial"),
                    ("Traqueal (insectos)", "traqueal"),
                    ("Cutánea (por la piel)", "cutanea"),
                    ("Mixta (cutánea + pulmonar)", "mixta"),
                ],
            },
            {
                "attr": "amamanta_crias",
                "label": "¿Amamanta / da leche a sus crías?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Sí (mamífero)", "sí"),
                    ("No", "no"),
                ],
            },
        ],
    },
    {
        "group": "🦶 Locomoción y Extremidades",
        "fields": [
            {
                "attr": "extremidades",
                "label": "¿Qué tipo de extremidades tiene?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Cuatro patas", "cuatro_patas"),
                    ("Dos patas (bípedo)", "dos_patas"),
                    ("Aletas (nadadoras)", "aletas"),
                    ("Seis patas (insecto)", "seis_patas"),
                    ("Ocho patas (arácnido)", "ocho_patas"),
                    ("Diez o más patas (crustáceo)", "diez_o_más_patas"),
                    ("Muchas patas (ciempiés/milpiés)", "muchas_patas"),
                    ("Tentáculos (pulpo/calamar)", "tentáculos"),
                    ("Ninguna (serpientes, gusanos)", "ninguna"),
                ],
            },
            {
                "attr": "locomocion",
                "label": "¿Cómo se desplaza principalmente?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Camina (cuadrúpedo / bípedo)", "camina"),
                    ("Vuela (en el aire)", "vuela"),
                    ("Nada (en agua)", "nada"),
                    ("Repta (rastrea por el suelo)", "repta"),
                    ("Salta (lagomorfos, rans, grillos)", "salta"),
                    ("Trepa (primates, ardillas, loros)", "trepa"),
                ],
            },
        ],
    },
    {
        "group": "🥩 Alimentación y Reproducción",
        "fields": [
            {
                "attr": "alimentacion",
                "label": "¿Cuál es su tipo de alimentación?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Carnívoro (solo carne)", "carnívoro"),
                    ("Herbívoro (solo plantas)", "herbívoro"),
                    ("Omnívoro (carne y plantas)", "omnívoro"),
                    ("Insectívoro (insectos)", "insectívoro"),
                    ("Filtrador (filtra partículas)", "filtrador"),
                ],
            },
            {
                "attr": "reproduccion",
                "label": "¿Cómo se reproduce?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Vivíparo (crías vivas)", "vivíparo"),
                    ("Ovíparo (pone huevos)", "ovíparo"),
                    ("Ovovivíparo (huevos internos)", "ovovivíparo"),
                ],
            },
            {
                "attr": "metamorfosis",
                "label": "¿Tiene metamorfosis?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Sí (mariposas, ranas, insectos)", "sí"),
                    ("No", "no"),
                ],
            },
        ],
    },
    {
        "group": "📏 Características Adicionales",
        "fields": [
            {
                "attr": "tamaño",
                "label": "¿Cuál es su tamaño aproximado?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Pequeño (< 30 cm)", "pequeño"),
                    ("Mediano (30 cm – 1 m)", "mediano"),
                    ("Grande (1 m – 3 m)", "grande"),
                    ("Muy grande (> 3 m)", "muy_grande"),
                ],
            },
            {
                "attr": "antenas",
                "label": "¿Tiene antenas?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Sí", "sí"),
                    ("No", "no"),
                ],
            },
            {
                "attr": "cola",
                "label": "¿Tiene cola prominente?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Sí", "sí"),
                    ("No", "no"),
                ],
            },
            {
                "attr": "veneno",
                "label": "¿Es venenoso?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Sí", "sí"),
                    ("No", "no"),
                ],
            },
            {
                "attr": "produce_seda",
                "label": "¿Produce seda o telaraña?",
                "options": [
                    ("— Seleccionar —", None),
                    ("Sí", "sí"),
                    ("No", "no"),
                ],
            },
        ],
    },
]


class FieldWidget(QWidget):
    """Widget para una pregunta individual (label + combo)."""

    def __init__(self, question_def: dict, parent=None):
        super().__init__(parent)
        self._attr = question_def["attr"]
        self._options = question_def["options"]
        self._setup_ui(question_def["label"])

    def _setup_ui(self, label_text: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 6)
        layout.setSpacing(3)

        self.label = QLabel(label_text)
        self.label.setObjectName("field_label")
        self.label.setWordWrap(True)

        self.combo = QComboBox()
        self.combo.setMinimumWidth(200)
        for display, value in self._options:
            self.combo.addItem(display, value)

        layout.addWidget(self.label)
        layout.addWidget(self.combo)

    @property
    def attr(self) -> str:
        return self._attr

    def get_value(self):
        """Retorna el valor seleccionado (None si no se seleccionó)."""
        return self.combo.currentData()

    def reset(self):
        self.combo.setCurrentIndex(0)

    def highlight(self, active: bool):
        if active:
            self.combo.setStyleSheet(
                f"QComboBox {{ border: 1px solid {ACCENT_BLUE}; }}")
        else:
            self.combo.setStyleSheet("")


class InputPanel(QWidget):
    """
    Panel de entrada con todas las preguntas visibles simultáneamente.
    Permite al usuario seleccionar las características del animal.
    """

    # Señal emitida cuando se presiona "Inferir"
    inference_requested = pyqtSignal(dict, str)  # facts_dict, mode

    def __init__(self, parent=None):
        super().__init__(parent)
        self._field_widgets: list = []
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(8)

        # ── Título del panel ──────────────────────────────────────────────
        header = QFrame()
        header.setObjectName("panel")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(16, 12, 16, 12)

        title_lbl = QLabel("🔬 Características del Animal")
        title_font = QFont("Segoe UI", 14, QFont.Bold)
        title_lbl.setFont(title_font)
        title_lbl.setStyleSheet(f"color: {TEXT_PRIMARY};")

        sub_lbl = QLabel("Complete las características observadas. "
                          "Los campos sin selección serán ignorados.")
        sub_lbl.setObjectName("subtitle")
        sub_lbl.setWordWrap(True)

        header_layout.addWidget(title_lbl)
        header_layout.addWidget(sub_lbl)
        main_layout.addWidget(header)

        # ── Área scrollable de preguntas ──────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(4, 4, 4, 4)
        scroll_layout.setSpacing(10)

        for group_def in QUESTIONS:
            group_box = QGroupBox(group_def["group"])
            group_layout = QVBoxLayout(group_box)
            group_layout.setSpacing(4)
            group_layout.setContentsMargins(10, 14, 10, 10)

            for field_def in group_def["fields"]:
                fw = FieldWidget(field_def)
                self._field_widgets.append(fw)
                group_layout.addWidget(fw)

            scroll_layout.addWidget(group_box)

        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll, 1)

        # ── Botones de acción ─────────────────────────────────────────────
        btn_frame = QFrame()
        btn_frame.setObjectName("panel")
        btn_layout = QVBoxLayout(btn_frame)
        btn_layout.setContentsMargins(12, 10, 12, 10)
        btn_layout.setSpacing(6)

        # Modo de encadenamiento
        mode_layout = QHBoxLayout()
        mode_lbl = QLabel("Modo:")
        mode_lbl.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 12px;")
        self.combo_mode = QComboBox()
        self.combo_mode.addItem("⏩ Encadenamiento Hacia Adelante", "forward")
        self.combo_mode.addItem("⏪ Encadenamiento Hacia Atrás", "backward")
        self.combo_mode.setMinimumWidth(260)
        mode_layout.addWidget(mode_lbl)
        mode_layout.addWidget(self.combo_mode, 1)
        btn_layout.addLayout(mode_layout)

        # Botones
        row = QHBoxLayout()
        self.btn_infer = QPushButton("🧠  Inferir Clasificación")
        self.btn_infer.setObjectName("btn_primary")
        self.btn_infer.clicked.connect(self._on_infer)

        self.btn_reset = QPushButton("🔄 Limpiar")
        self.btn_reset.setObjectName("btn_secondary")
        self.btn_reset.clicked.connect(self._on_reset)

        row.addWidget(self.btn_infer, 2)
        row.addWidget(self.btn_reset, 1)
        btn_layout.addLayout(row)

        # Ejemplos rápidos
        ex_lbl = QLabel("Cargar ejemplo:")
        ex_lbl.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 11px;")
        ex_row = QHBoxLayout()
        for name, facts in self._get_examples():
            btn = QPushButton(name)
            btn.setObjectName("btn_secondary")
            btn.setStyleSheet(
                f"QPushButton{{font-size:10px; padding:4px 8px; "
                f"min-height:24px; border-radius:4px;}}")
            btn.clicked.connect(lambda checked, f=facts: self._load_example(f))
            ex_row.addWidget(btn)
        ex_row.addStretch()

        btn_layout.addWidget(ex_lbl)
        btn_layout.addLayout(ex_row)

        main_layout.addWidget(btn_frame)

    def _on_infer(self):
        facts = self.get_facts()
        mode = self.combo_mode.currentData()
        self.inference_requested.emit(facts, mode)

    def _on_reset(self):
        for fw in self._field_widgets:
            fw.reset()

    def _load_example(self, facts: dict):
        """Carga un ejemplo predefinido en los combos."""
        self._on_reset()
        for fw in self._field_widgets:
            val = facts.get(fw.attr)
            if val:
                for i in range(fw.combo.count()):
                    if fw.combo.itemData(i) == val:
                        fw.combo.setCurrentIndex(i)
                        break

    def get_facts(self) -> dict:
        """Retorna un dict con solo los atributos que tienen valor seleccionado."""
        result = {}
        for fw in self._field_widgets:
            val = fw.get_value()
            if val is not None:
                result[fw.attr] = val
        return result

    def _get_examples(self) -> list:
        """Ejemplos predefinidos para demostración."""
        return [
            ("🦁 León", {
                "columna_vertebral": "sí", "cubierta_corporal": "pelaje",
                "temperatura": "homeotermo", "habitat": "terrestre",
                "ambiente_acuatico": "no_aplica", "respiracion": "pulmonar",
                "amamanta_crias": "sí", "extremidades": "cuatro_patas",
                "locomocion": "camina", "alimentacion": "carnívoro",
                "reproduccion": "vivíparo", "tamaño": "grande",
                "antenas": "no", "cola": "sí", "metamorfosis": "no",
                "veneno": "no",
            }),
            ("🐦 Águila", {
                "columna_vertebral": "sí", "cubierta_corporal": "plumas",
                "temperatura": "homeotermo", "habitat": "terrestre",
                "ambiente_acuatico": "no_aplica", "respiracion": "pulmonar",
                "amamanta_crias": "no", "extremidades": "dos_patas",
                "locomocion": "vuela", "alimentacion": "carnívoro",
                "reproduccion": "ovíparo", "tamaño": "grande",
                "antenas": "no", "cola": "sí", "metamorfosis": "no",
            }),
            ("🐸 Rana", {
                "columna_vertebral": "sí", "cubierta_corporal": "piel_desnuda",
                "temperatura": "poiquilotermo", "habitat": "anfibio",
                "ambiente_acuatico": "agua_dulce", "respiracion": "mixta",
                "amamanta_crias": "no", "extremidades": "cuatro_patas",
                "locomocion": "salta", "alimentacion": "insectívoro",
                "reproduccion": "ovíparo", "tamaño": "pequeño",
                "antenas": "no", "cola": "no", "metamorfosis": "sí",
            }),
            ("🦋 Mariposa", {
                "columna_vertebral": "no", "cubierta_corporal": "exoesqueleto",
                "temperatura": "poiquilotermo", "habitat": "terrestre",
                "ambiente_acuatico": "no_aplica", "respiracion": "traqueal",
                "amamanta_crias": "no", "extremidades": "seis_patas",
                "locomocion": "vuela", "alimentacion": "herbívoro",
                "reproduccion": "ovíparo", "tamaño": "pequeño",
                "antenas": "sí", "cola": "no", "metamorfosis": "sí",
            }),
            ("🐙 Pulpo", {
                "columna_vertebral": "no", "cubierta_corporal": "ninguna",
                "temperatura": "poiquilotermo", "habitat": "acuático",
                "ambiente_acuatico": "marino", "respiracion": "branquial",
                "amamanta_crias": "no", "extremidades": "tentáculos",
                "locomocion": "nada", "alimentacion": "carnívoro",
                "reproduccion": "ovíparo", "tamaño": "mediano",
                "antenas": "no", "cola": "no", "metamorfosis": "no",
            }),
        ]


# Importación tardía para evitar circular
from gui.styles import TEXT_MUTED
