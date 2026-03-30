"""
VENTANA PRINCIPAL (Main Window)
================================
Integra los tres paneles y coordina los motores de inferencia
usando la librería experta (PyKnow).
"""

import sys
import traceback
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QFrame, QSplitter, QStatusBar, QApplication,
    QMessageBox
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QColor, QPalette

from gui.styles import (
    GLOBAL_QSS, BG_DARK, BG_PANEL, TEXT_PRIMARY,
    TEXT_SECONDARY, ACCENT_BLUE, ACCENT_GREEN,
    BORDER_COLOR, TEXT_MUTED
)
from gui.input_panel import InputPanel
from gui.inference_panel import InferencePanel
from gui.result_panel import ResultPanel

from knowledge_base.forward_engine import ForwardChainEngine, FactBaseCompat
from knowledge_base.backward_engine import BackwardChainEngine
from knowledge_base.knowledge_base import InferenceStep


# ─────────────────────────────────────────────────────────────────────────────
# Worker thread para ejecutar la inferencia sin bloquear la GUI
# ─────────────────────────────────────────────────────────────────────────────
class InferenceWorker(QThread):
    """Ejecuta el motor de inferencia en un hilo separado."""

    finished_forward = pyqtSignal(list, dict, dict, object)
    finished_backward = pyqtSignal(list, dict, str, object)
    error_occurred = pyqtSignal(str)

    def __init__(self, facts_dict: dict, mode: str, bc_goal: tuple = None):
        super().__init__()
        self._facts = facts_dict
        self._mode = mode
        self._bc_goal = bc_goal

    def run(self):
        try:
            if self._mode == "forward":
                engine = ForwardChainEngine(self._facts)
                final_fb, trace = engine.run()
                result = engine.get_classification()
                summary = engine.get_summary()
                self.finished_forward.emit(trace, result, summary, final_fb)

            elif self._mode == "backward":
                bc_engine = BackwardChainEngine(self._facts)
                attr, val = self._bc_goal
                goal_label = f"{attr} = '{val}'"
                success, root = bc_engine.prove_goal(attr, val)
                nodes = bc_engine.get_proof_steps_flat()

                # También ejecutar FC para resultado completo
                fc_engine = ForwardChainEngine(self._facts)
                fc_final_fb, _ = fc_engine.run()
                result = fc_engine.get_classification()

                self.finished_backward.emit(
                    nodes, result, goal_label, fc_final_fb)

        except Exception as e:
            self.error_occurred.emit(traceback.format_exc())


# ─────────────────────────────────────────────────────────────────────────────
# Ventana Principal
# ─────────────────────────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    """Ventana principal del Sistema Experto de Identificación Taxonómica."""

    def __init__(self):
        super().__init__()
        self._worker = None
        self._last_fact_base = None
        self._last_fired_rules = []
        self._setup_window()
        self._setup_ui()
        self._connect_signals()

    def _setup_window(self):
        self.setWindowTitle(
            "🦁 Sistema Experto — Identificación Taxonómica de Animales")
        self.setMinimumSize(1400, 820)
        self.resize(1500, 900)
        self.setStyleSheet(GLOBAL_QSS)

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(10, 8, 10, 4)
        root_layout.setSpacing(6)

        # ── Barra de título ────────────────────────────────────────────────
        title_bar = self._build_title_bar()
        root_layout.addWidget(title_bar)

        # ── Splitter de tres paneles ───────────────────────────────────────
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)

        self.input_panel = InputPanel()
        self.input_panel.setMinimumWidth(340)

        self.inference_panel = InferencePanel()
        self.inference_panel.setMinimumWidth(420)

        self.result_panel = ResultPanel()
        self.result_panel.setMinimumWidth(340)

        splitter.addWidget(self.input_panel)
        splitter.addWidget(self.inference_panel)
        splitter.addWidget(self.result_panel)
        splitter.setSizes([370, 480, 380])

        root_layout.addWidget(splitter, 1)

        # ── Status bar ─────────────────────────────────────────────────────
        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet(
            f"QStatusBar {{ background: {BG_PANEL}; color: {TEXT_MUTED}; "
            f"font-size: 11px; border-top: 1px solid {BORDER_COLOR}; }}")
        self.setStatusBar(self.status_bar)
        self._set_status(
            "Motor experta cargado  •  "
            "Seleccione las características del animal y presione 'Inferir'"
        )

    def _build_title_bar(self) -> QFrame:
        frame = QFrame()
        frame.setObjectName("panel")
        frame.setMaximumHeight(70)
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(16, 8, 16, 8)

        logo = QLabel("🦠")
        logo.setStyleSheet("font-size: 32px;")
        layout.addWidget(logo)

        text_col = QVBoxLayout()
        text_col.setSpacing(1)
        main_title = QLabel("Sistema Experto — Identificación Taxonómica de Animales")
        main_title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        main_title.setStyleSheet(f"color: {TEXT_PRIMARY};")

        sub_title = QLabel(
            "Motor de inferencia experta (PyKnow) con encadenamiento "
            "hacia adelante (RETE) y hacia atrás  •  PyQt5")
        sub_title.setStyleSheet(f"color: {TEXT_SECONDARY}; font-size: 11px;")

        text_col.addWidget(main_title)
        text_col.addWidget(sub_title)
        layout.addLayout(text_col, 1)

        kb_info = QLabel(
            "📚 experta (PyKnow)\n"
            "🔬 4 niveles taxonómicos")
        kb_info.setStyleSheet(
            f"color: {ACCENT_GREEN}; font-size: 11px; "
            f"font-family: Consolas; text-align: right;")
        kb_info.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        layout.addWidget(kb_info)

        return frame

    def _connect_signals(self):
        self.input_panel.inference_requested.connect(self._on_inference_requested)
        self.inference_panel.inference_complete.connect(self._on_inference_complete)

    def _on_inference_requested(self, facts_dict: dict, mode: str):
        if not facts_dict:
            QMessageBox.warning(
                self, "Sin datos",
                "Por favor seleccione al menos una característica del animal.")
            return

        self._set_status(
            f"Ejecutando inferencia con {len(facts_dict)} hechos iniciales…")
        self.result_panel.clear()
        self.input_panel.btn_infer.setEnabled(False)

        if mode == "forward":
            self._run_forward(facts_dict)
        else:
            self._run_backward(facts_dict)

    def _run_forward(self, facts_dict: dict):
        self._worker = InferenceWorker(facts_dict, "forward")
        self._worker.finished_forward.connect(self._on_fc_done)
        self._worker.error_occurred.connect(self._on_worker_error)
        self._worker.start()

    def _run_backward(self, facts_dict: dict):
        bc_engine = BackwardChainEngine(facts_dict)
        available = bc_engine.get_available_goals()
        bc_goal = self._select_bc_goal(facts_dict, available)

        self._worker = InferenceWorker(facts_dict, "backward", bc_goal=bc_goal)
        self._worker.finished_backward.connect(self._on_bc_done)
        self._worker.error_occurred.connect(self._on_worker_error)
        self._worker.start()

    def _select_bc_goal(self, facts: dict, available: list) -> tuple:
        """Selecciona automáticamente el objetivo más relevante para BC."""
        col = facts.get("columna_vertebral")
        cub = facts.get("cubierta_corporal")
        ama = facts.get("amamanta_crias")
        ext = facts.get("extremidades")
        met = facts.get("metamorfosis")
        res = facts.get("respiracion")

        if cub == "pelaje" or (col == "sí" and ama == "sí"):
            return ("clase", "Mammalia")
        if cub == "plumas":
            return ("clase", "Aves")
        if cub == "piel_desnuda" and met == "sí":
            return ("clase", "Amphibia")
        if cub == "escamas" and res == "branquial":
            return ("clase", "Actinopterygii")
        if cub == "escamas":
            return ("clase", "Reptilia")
        if ext == "seis_patas" and cub == "exoesqueleto":
            return ("clase", "Insecta")
        if ext == "ocho_patas" and cub == "exoesqueleto":
            return ("clase", "Arachnida")
        if ext == "tentáculos":
            return ("clase", "Cephalopoda")
        if cub == "concha":
            return ("clase", "Gastropoda")
        if col == "sí":
            return ("tipo", "vertebrado")
        if col == "no":
            return ("tipo", "invertebrado")

        for g in available:
            if g["attribute"] == "tipo":
                return (g["attribute"], g["value"])
        return ("tipo", "vertebrado")

    # ── Callbacks de Workers ──────────────────────────────────────────────────
    def _on_fc_done(self, trace, result, summary, final_fb):
        self._last_fact_base = final_fb
        self._last_fired_rules = [
            s.rule for s in trace if s.status == InferenceStep.STATUS_FIRED
        ]

        self.inference_panel.start_forward_animation(trace, result, summary)
        self.input_panel.btn_infer.setEnabled(True)

        n = summary.get("reglas_disparadas", 0)
        self._set_status(
            f"✅ Encadenamiento hacia adelante (experta/RETE) completado — "
            f"{n} reglas disparadas — "
            f"{summary.get('nuevos_hechos', 0)} hechos inferidos")

    def _on_bc_done(self, bc_nodes, result, goal_label, final_fb):
        self._last_fact_base = final_fb
        self._last_fired_rules = []

        self.inference_panel.start_backward_animation(
            bc_nodes, result, goal_label)
        self.input_panel.btn_infer.setEnabled(True)

        self._set_status(
            f"✅ Encadenamiento hacia atrás completado — "
            f"Objetivo: {goal_label} — "
            f"{len(bc_nodes)} nodos explorados")

    def _on_inference_complete(self, result: dict):
        if self._last_fact_base:
            self.result_panel.update_result(
                result, self._last_fact_base, self._last_fired_rules)

    def _on_worker_error(self, error_msg: str):
        self.input_panel.btn_infer.setEnabled(True)
        QMessageBox.critical(
            self, "Error en el Motor de Inferencia",
            f"Ocurrió un error durante la inferencia:\n\n{error_msg}")
        self._set_status("❌ Error en el motor de inferencia.")

    def _set_status(self, msg: str):
        self.status_bar.showMessage(msg)
