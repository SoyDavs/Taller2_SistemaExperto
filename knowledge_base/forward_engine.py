"""
MOTOR DE ENCADENAMIENTO HACIA ADELANTE (Forward Chaining)
==========================================================
Wrapper sobre el motor experta (RETE) para mantener la interfaz
compatible con la GUI existente.
"""
import knowledge_base.compat  # noqa
from knowledge_base.knowledge_base import (
    AnimalExpert, Animal, Clasificacion,
    InferenceStep, run_forward_inference
)


class ForwardChainEngine:
    """
    Interfaz compatible con la GUI para el motor experta.
    Internamente usa AnimalExpert (experta.KnowledgeEngine).
    """

    def __init__(self, user_facts: dict):
        self.user_facts = dict(user_facts)
        self.trace = []
        self.fired_rules = []
        self.total_iterations = 0
        self.rules_checked = 0
        self.rules_fired = 0
        self._engine = None
        self._result = {}

    def run(self, step_callback=None, delay_ms=0):
        """Ejecuta la inferencia usando experta."""
        engine, result, trace, fired = run_forward_inference(self.user_facts)
        self._engine = engine
        self._result = result
        self.trace = trace
        self.fired_rules = fired
        self.rules_fired = len(fired)
        self.total_iterations = engine.iteration
        self.rules_checked = len(trace)
        return self._build_fact_base(), self.trace

    def _build_fact_base(self):
        """Construye un objeto compatible con FactBase para la GUI."""
        return FactBaseCompat(self.user_facts, self._engine.inferred if self._engine else {})

    def get_classification(self) -> dict:
        return dict(self._result)

    def get_summary(self) -> dict:
        return {
            "iteraciones": self.total_iterations,
            "reglas_evaluadas": self.rules_checked,
            "reglas_disparadas": self.rules_fired,
            "nuevos_hechos": len(self._engine.inferred) if self._engine else 0,
            "hechos_totales": len(self.user_facts) + (len(self._engine.inferred) if self._engine else 0),
        }

    def collect_steps(self) -> list:
        if not self.trace:
            self.run()
        return self.trace


class FactCompat:
    """Hecho compatible con la interfaz de la GUI."""
    def __init__(self, attribute, value, source="usuario", derived_from_rule=None):
        self.attribute = attribute
        self.value = value
        self.source = source
        self.derived_from_rule = derived_from_rule

    def __str__(self):
        return f"{self.attribute} = '{self.value}'"


class FactBaseCompat:
    """Base de hechos compatible con la interfaz de la GUI."""
    def __init__(self, user_facts: dict, inferred: dict):
        self._user = user_facts
        self._inferred = inferred

    def get_user_facts(self):
        return [FactCompat(k, v, "usuario") for k, v in self._user.items()]

    def get_inferred_facts(self):
        return [FactCompat(k, v, "inferido") for k, v in self._inferred.items()]

    def get_all(self):
        return self.get_user_facts() + self.get_inferred_facts()

    def get_value(self, attr):
        if attr in self._inferred:
            return self._inferred[attr]
        return self._user.get(attr)

    def query(self, attr, value):
        return self.get_value(attr) == value

    def __len__(self):
        return len(self._user) + len(self._inferred)

    def copy(self):
        return FactBaseCompat(dict(self._user), dict(self._inferred))
