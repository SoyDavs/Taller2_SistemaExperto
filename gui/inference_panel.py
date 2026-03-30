"""
PANEL DE INFERENCIA EN TIEMPO REAL (Inference Panel)
======================================================
Visualiza paso a paso el proceso de encadenamiento:
  - Encadenamiento Hacia Adelante: muestra cada regla siendo evaluada,
    las que se disparan (verde) y las que se omiten.
  - Encadenamiento Hacia Atrás: muestra el árbol de prueba recursivo.

La animación usa QTimer para mostrar pasos con delay configurable.
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QListWidget, QListWidgetItem, QFrame, QPushButton,
    QSlider, QProgressBar, QSplitter, QTextEdit, QScrollBar
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread, pyqtSlot
from PyQt5.QtGui import QColor, QFont, QBrush, QTextCursor

from gui.styles import (
    BG_CARD, BG_PANEL, TEXT_PRIMARY, TEXT_SECONDARY,
    COLOR_FIRED, COLOR_PARTIAL, COLOR_SKIPPED,
    COLOR_NEW_FACT, COLOR_FAILED, COLOR_PROVEN,
    COLOR_RULE_BC, COLOR_FACT_BC, ACCENT_BLUE,
    FONT_MONO, TEXT_MUTED, ACCENT_GREEN, ACCENT_YELLOW,
    ACCENT_ORANGE, BORDER_COLOR
)
from knowledge_base.knowledge_base import InferenceStep
from knowledge_base.backward_engine import BCNode


# ─────────────────────────────────────────────────────────────────────────────
# Widget de log animado (lista de pasos de inferencia)
# ─────────────────────────────────────────────────────────────────────────────
class InferenceLogWidget(QListWidget):
    """Lista animada que muestra los pasos de inferencia."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFont(QFont(FONT_MONO, 10))
        self.setSpacing(1)

    def add_fc_step(self, step):
        """Añade un paso de encadenamiento hacia adelante."""
        rule = step.rule

        if step.status == InferenceStep.STATUS_FIRED:
            header = self._make_item(
                f"  ✅ [{rule.rule_id}] {rule.name}",
                COLOR_FIRED, bold=True
            )
            self.addItem(header)
            # Mostrar condiciones (ahora es un string descriptivo)
            conds_desc = getattr(step, 'conditions_desc', '')
            if conds_desc:
                self.addItem(self._make_item(
                    f"      SI  {conds_desc}", COLOR_FIRED, bold=False, size=9))
            # Nuevos hechos derivados (ahora son strings)
            for fact in step.new_facts:
                if isinstance(fact, str):
                    self.addItem(self._make_item(
                        f"      ⚡ NUEVO: {fact}",
                        COLOR_NEW_FACT, bold=True, size=10))
                else:
                    self.addItem(self._make_item(
                        f"      ⚡ NUEVO: {fact.attribute} = '{fact.value}'",
                        COLOR_NEW_FACT, bold=True, size=10))
            self.addItem(self._make_item("", None))

        elif step.status == InferenceStep.STATUS_PARTIAL:
            self.addItem(self._make_item(
                f"  ⚠ [{rule.rule_id}] {rule.name} — PARCIAL",
                COLOR_PARTIAL, bold=False
            ))
            for cond in step.met_conditions:
                self.addItem(self._make_item(
                    f"      ✓  {cond}", COLOR_PARTIAL, bold=False, size=9))
            for cond in step.unmet_conditions:
                self.addItem(self._make_item(
                    f"      ✗  {cond}", COLOR_SKIPPED, bold=False, size=9))

        else:
            self.addItem(self._make_item(
                f"  ◦ [{rule.rule_id}] {rule.name}",
                COLOR_SKIPPED, bold=False, size=9
            ))

        self.scrollToBottom()

    def add_bc_node(self, node: BCNode):
        """Añade un nodo del árbol de prueba (encadenamiento hacia atrás)."""
        indent = "  " * node.depth

        if node.node_type == BCNode.NODE_GOAL:
            color = ACCENT_BLUE
            bold = True
        elif node.node_type == BCNode.NODE_PROVEN:
            color = COLOR_PROVEN
            bold = True
        elif node.node_type == BCNode.NODE_FAILED:
            color = COLOR_FAILED
            bold = True
        elif node.node_type == BCNode.NODE_RULE:
            color = COLOR_RULE_BC
            bold = False
        elif node.node_type == BCNode.NODE_FACT:
            color = COLOR_FACT_BC
            bold = False
        else:
            color = TEXT_SECONDARY
            bold = False

        item = self._make_item(f"{indent}{node.label}", color, bold)
        self.addItem(item)
        self.scrollToBottom()

    def add_separator(self, text: str = ""):
        sep = QListWidgetItem(f"  ── {text} " + "─" * max(0, 50 - len(text)))
        sep.setForeground(QBrush(QColor(BORDER_COLOR)))
        sep.setFlags(Qt.NoItemFlags)
        self.addItem(sep)

    def add_header(self, text: str, color: str = ACCENT_BLUE):
        item = self._make_item(f"▶ {text}", color, bold=True, size=11)
        self.addItem(item)

    def _make_item(self, text: str, color, bold: bool = False,
                   size: int = 10) -> QListWidgetItem:
        item = QListWidgetItem(text)
        if color:
            item.setForeground(QBrush(QColor(color)))
        font = QFont(FONT_MONO, size)
        font.setBold(bold)
        item.setFont(font)
        item.setFlags(Qt.ItemIsEnabled)
        return item

    def clear_log(self):
        self.clear()


# ─────────────────────────────────────────────────────────────────────────────
# Panel principal de inferencia
# ─────────────────────────────────────────────────────────────────────────────
class InferencePanel(QWidget):
    """
    Panel central que muestra el proceso de inferencia en tiempo real.

    Soporta dos modos:
      - forward: muestra reglas siendo evaluadas paso a paso
      - backward: muestra el árbol de prueba recursivo
    """

    inference_complete = pyqtSignal(dict)   # Emite resultado taxonómico

    def __init__(self, parent=None):
        super().__init__(parent)
        self._steps: list = []
        self._current_step_idx: int = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._show_next_step)
        self._speed_ms: int = 80
        self._mode: str = "forward"
        self._result: dict = {}
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # ── Header ────────────────────────────────────────────────────────
        header = QFrame()
        header.setObjectName("panel")
        h_layout = QVBoxLayout(header)
        h_layout.setContentsMargins(14, 10, 14, 10)
        h_layout.setSpacing(4)

        title_row = QHBoxLayout()
        self.title_lbl = QLabel("⚙️  Procesamiento de Inferencia")
        self.title_lbl.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.title_lbl.setStyleSheet(f"color: {TEXT_PRIMARY};")

        self.status_lbl = QLabel("En espera…")
        self.status_lbl.setStyleSheet(
            f"color: {TEXT_SECONDARY}; font-size: 12px;")

        title_row.addWidget(self.title_lbl)
        title_row.addStretch()
        title_row.addWidget(self.status_lbl)
        h_layout.addLayout(title_row)

        # Barra de progreso
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setFixedHeight(5)
        self.progress.setTextVisible(False)
        h_layout.addWidget(self.progress)

        layout.addWidget(header)

        # ── Controles de velocidad ─────────────────────────────────────────
        ctrl_frame = QFrame()
        ctrl_frame.setObjectName("panel")
        ctrl_layout = QHBoxLayout(ctrl_frame)
        ctrl_layout.setContentsMargins(12, 8, 12, 8)
        ctrl_layout.setSpacing(8)

        speed_lbl = QLabel("Velocidad:")
        speed_lbl.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 11px;")
        ctrl_layout.addWidget(speed_lbl)

        lbl_slow = QLabel("🐢")
        lbl_slow.setStyleSheet("font-size: 14px;")
        ctrl_layout.addWidget(lbl_slow)

        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(1, 10)
        self.speed_slider.setValue(6)
        self.speed_slider.setFixedWidth(120)
        self.speed_slider.valueChanged.connect(self._on_speed_changed)
        ctrl_layout.addWidget(self.speed_slider)

        lbl_fast = QLabel("🐇")
        lbl_fast.setStyleSheet("font-size: 14px;")
        ctrl_layout.addWidget(lbl_fast)

        ctrl_layout.addStretch()

        # Contador de pasos
        self.step_counter = QLabel("Paso: 0 / 0")
        self.step_counter.setStyleSheet(
            f"color: {TEXT_SECONDARY}; font-size: 11px; font-family: {FONT_MONO};")
        ctrl_layout.addWidget(self.step_counter)

        # Botón pausa/reanuda
        self.btn_pause = QPushButton("⏸ Pausar")
        self.btn_pause.setObjectName("btn_secondary")
        self.btn_pause.setFixedWidth(90)
        self.btn_pause.clicked.connect(self._on_toggle_pause)
        ctrl_layout.addWidget(self.btn_pause)

        # Botón limpiar
        btn_clear = QPushButton("🗑 Limpiar")
        btn_clear.setObjectName("btn_secondary")
        btn_clear.setFixedWidth(80)
        btn_clear.clicked.connect(self._on_clear)
        ctrl_layout.addWidget(btn_clear)

        layout.addWidget(ctrl_frame)

        # ── Log de inferencia ──────────────────────────────────────────────
        self.log = InferenceLogWidget()
        layout.addWidget(self.log, 1)

        # ── Stats footer ───────────────────────────────────────────────────
        self.stats_lbl = QLabel("")
        self.stats_lbl.setStyleSheet(
            f"color: {TEXT_MUTED}; font-size: 10px; "
            f"font-family: {FONT_MONO}; padding: 4px 8px;")
        self.stats_lbl.setAlignment(Qt.AlignRight)
        layout.addWidget(self.stats_lbl)

    # ── Slots de control ─────────────────────────────────────────────────────
    def _on_speed_changed(self, val: int):
        # val 1=lento, 10=rápido → delay 300..10 ms
        self._speed_ms = max(5, 310 - val * 30)
        if self._timer.isActive():
            self._timer.setInterval(self._speed_ms)

    def _on_toggle_pause(self):
        if self._timer.isActive():
            self._timer.stop()
            self.btn_pause.setText("▶ Reanudar")
        else:
            self._timer.start(self._speed_ms)
            self.btn_pause.setText("⏸ Pausar")

    def _on_clear(self):
        self._timer.stop()
        self.log.clear_log()
        self.progress.setValue(0)
        self.status_lbl.setText("En espera…")
        self.step_counter.setText("Paso: 0 / 0")
        self.stats_lbl.setText("")

    # ── API pública ──────────────────────────────────────────────────────────
    def start_forward_animation(self, steps: list, result: dict,
                                 summary: dict):
        """Inicia la animación de encadenamiento hacia adelante."""
        self._timer.stop()
        self.log.clear_log()
        self._steps = steps
        self._current_step_idx = 0
        self._mode = "forward"
        self._result = result

        fired = sum(1 for s in steps if s.status == InferenceStep.STATUS_FIRED)

        self.log.add_header(
            f"ENCADENAMIENTO HACIA ADELANTE  |  "
            f"{len(steps)} evaluaciones  |  {fired} reglas disparadas",
            ACCENT_GREEN
        )
        self.log.add_separator()

        self.status_lbl.setText(f"▶ Ejecutando… ({len(steps)} pasos)")
        self.progress.setValue(0)
        self.step_counter.setText(f"Paso: 0 / {len(steps)}")

        self.btn_pause.setText("⏸ Pausar")
        self._timer.start(self._speed_ms)

        # Stats al final
        stats_parts = [
            f"Iteraciones: {summary.get('iteraciones', '?')}",
            f"Reglas evaluadas: {summary.get('reglas_evaluadas', '?')}",
            f"Reglas disparadas: {summary.get('reglas_disparadas', '?')}",
            f"Nuevos hechos: {summary.get('nuevos_hechos', '?')}",
        ]
        self._pending_stats = "   |   ".join(stats_parts)

    def start_backward_animation(self, bc_nodes: list, result: dict,
                                  goal_label: str):
        """Inicia la animación de encadenamiento hacia atrás."""
        self._timer.stop()
        self.log.clear_log()
        self._steps = bc_nodes
        self._current_step_idx = 0
        self._mode = "backward"
        self._result = result

        self.log.add_header(
            f"ENCADENAMIENTO HACIA ATRÁS  |  Objetivo: {goal_label}",
            ACCENT_BLUE
        )
        self.log.add_separator()

        self.status_lbl.setText(f"▶ Probando… ({len(bc_nodes)} nodos)")
        self.progress.setValue(0)
        self.step_counter.setText(f"Paso: 0 / {len(bc_nodes)}")

        self.btn_pause.setText("⏸ Pausar")
        self._timer.start(self._speed_ms)
        self._pending_stats = f"Árbol de prueba: {len(bc_nodes)} nodos explorados"

    # ── Timer callback ────────────────────────────────────────────────────────
    @pyqtSlot()
    def _show_next_step(self):
        if self._current_step_idx >= len(self._steps):
            self._on_animation_complete()
            return

        step = self._steps[self._current_step_idx]

        if self._mode == "forward":
            self.log.add_fc_step(step)
        else:
            self.log.add_bc_node(step)

        self._current_step_idx += 1
        total = len(self._steps)
        pct = int(self._current_step_idx / total * 100)
        self.progress.setValue(pct)
        self.step_counter.setText(
            f"Paso: {self._current_step_idx} / {total}")

    def _on_animation_complete(self):
        self._timer.stop()
        self.progress.setValue(100)
        self.btn_pause.setText("▶ Reanudar")

        # Mostrar resultado final
        self.log.add_separator("RESULTADO FINAL")
        if self._result:
            for key, val in self._result.items():
                icon = {
                    "reino": "🌍", "filo": "🔬", "subfilo": "🦴",
                    "clase": "📚", "subclase": "📖", "orden": "📋",
                    "suborden": "📄", "familia": "🏷️",
                    "especie_representativa": "🦁", "tipo": "🔗"
                }.get(key, "•")
                self.log.add_bc_node(BCNode(
                    BCNode.NODE_PROVEN,
                    f"{icon}  {key.upper()}: {val}", depth=0
                ))
        else:
            self.log.add_bc_node(BCNode(
                BCNode.NODE_FAILED,
                "No se pudo determinar la clasificación con los datos proporcionados.",
                depth=0
            ))

        self.stats_lbl.setText(getattr(self, "_pending_stats", ""))
        mode_name = ("Hacia Adelante" if self._mode == "forward"
                     else "Hacia Atrás")
        self.status_lbl.setText(
            f"✅ Completado — Encadenamiento {mode_name}")
        self.inference_complete.emit(self._result)
