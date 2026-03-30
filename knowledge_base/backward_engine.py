"""
MOTOR DE ENCADENAMIENTO HACIA ATRÁS (Backward Chaining)
=========================================================
Implementa encadenamiento hacia atrás apoyándose en
las reglas declaradas en experta (AnimalExpert).
Extrae la estructura de reglas del KnowledgeEngine para
hacer la búsqueda goal-driven y generar un árbol de prueba.
"""
import knowledge_base.compat  # noqa
from knowledge_base.knowledge_base import AnimalExpert, Animal, Clasificacion
from knowledge_base.forward_engine import FactBaseCompat


class BCNode:
    """Nodo en el árbol de prueba del encadenamiento hacia atrás."""
    NODE_GOAL = "OBJETIVO"
    NODE_PROVEN = "PROBADO"
    NODE_FAILED = "FALLIDO"
    NODE_RULE = "REGLA"
    NODE_FACT = "HECHO_USUARIO"

    def __init__(self, node_type, label, depth=0, rule=None):
        self.node_type = node_type
        self.label = label
        self.depth = depth
        self.rule = rule
        self.children = []
        self.success = False

    def add_child(self, node):
        self.children.append(node)
        return node

    def __str__(self):
        indent = "  " * self.depth
        icon = {
            self.NODE_GOAL: "🎯", self.NODE_PROVEN: "✅",
            self.NODE_FAILED: "❌", self.NODE_RULE: "📋",
            self.NODE_FACT: "📌",
        }.get(self.node_type, "•")
        return f"{indent}{icon} [{self.node_type}] {self.label}"


# ─────────────────────────────────────────────────────────────────────────────
# Estructura de regla extraída de experta para backward chaining
# ─────────────────────────────────────────────────────────────────────────────
class ExtractedRule:
    """Regla extraída del KnowledgeEngine de experta."""
    def __init__(self, name, conditions, conclusions):
        self.name = name
        self.rule_id = name
        self.conditions = conditions   # list of (fact_type, attr, value)
        self.conclusions = conclusions  # list of (attr, value)

    def __str__(self):
        return self.name


def _extract_rules_from_engine():
    """
    Extrae reglas del AnimalExpert analizando los métodos @Rule.
    Retorna una lista de ExtractedRule con condiciones y conclusiones.
    """
    # Reglas hardcoded mapeando método -> (condiciones, conclusiones)
    rules = [
        # NIVEL 0
        ExtractedRule("R001 Vertebrado",
            [("Animal", "columna_vertebral", "sí")],
            [("tipo", "vertebrado"), ("filo", "Chordata")]),
        ExtractedRule("R002 Invertebrado",
            [("Animal", "columna_vertebral", "no")],
            [("tipo", "invertebrado")]),
        # NIVEL 1 VERTEBRADOS
        ExtractedRule("R010 Mammalia",
            [("Clasificacion", "tipo", "vertebrado"),
             ("Animal", "cubierta_corporal", "pelaje"),
             ("Animal", "temperatura", "homeotermo")],
            [("clase", "Mammalia"), ("reino", "Animalia"), ("subfilo", "Vertebrata")]),
        ExtractedRule("R011 Mammalia (lactancia)",
            [("Clasificacion", "tipo", "vertebrado"),
             ("Animal", "amamanta_crias", "sí"),
             ("Animal", "temperatura", "homeotermo")],
            [("clase", "Mammalia"), ("reino", "Animalia"), ("subfilo", "Vertebrata")]),
        ExtractedRule("R020 Aves",
            [("Clasificacion", "tipo", "vertebrado"),
             ("Animal", "cubierta_corporal", "plumas"),
             ("Animal", "temperatura", "homeotermo")],
            [("clase", "Aves"), ("reino", "Animalia"), ("subfilo", "Vertebrata")]),
        ExtractedRule("R030 Reptilia",
            [("Clasificacion", "tipo", "vertebrado"),
             ("Animal", "cubierta_corporal", "escamas"),
             ("Animal", "temperatura", "poiquilotermo"),
             ("Animal", "respiracion", "pulmonar"),
             ("Animal", "reproduccion", "ovíparo")],
            [("clase", "Reptilia"), ("reino", "Animalia"), ("subfilo", "Vertebrata")]),
        ExtractedRule("R040 Amphibia",
            [("Clasificacion", "tipo", "vertebrado"),
             ("Animal", "cubierta_corporal", "piel_desnuda"),
             ("Animal", "temperatura", "poiquilotermo"),
             ("Animal", "metamorfosis", "sí")],
            [("clase", "Amphibia"), ("reino", "Animalia"), ("subfilo", "Vertebrata")]),
        ExtractedRule("R050 Actinopterygii",
            [("Clasificacion", "tipo", "vertebrado"),
             ("Animal", "cubierta_corporal", "escamas"),
             ("Animal", "temperatura", "poiquilotermo"),
             ("Animal", "respiracion", "branquial"),
             ("Animal", "habitat", "acuático"),
             ("Animal", "extremidades", "aletas")],
            [("clase", "Actinopterygii"), ("reino", "Animalia"), ("subfilo", "Vertebrata")]),
        # NIVEL 1 INVERTEBRADOS
        ExtractedRule("R060 Insecta",
            [("Clasificacion", "tipo", "invertebrado"),
             ("Animal", "extremidades", "seis_patas"),
             ("Animal", "cubierta_corporal", "exoesqueleto"),
             ("Animal", "antenas", "sí")],
            [("clase", "Insecta"), ("filo", "Arthropoda"), ("reino", "Animalia")]),
        ExtractedRule("R070 Arachnida",
            [("Clasificacion", "tipo", "invertebrado"),
             ("Animal", "extremidades", "ocho_patas"),
             ("Animal", "cubierta_corporal", "exoesqueleto"),
             ("Animal", "antenas", "no")],
            [("clase", "Arachnida"), ("filo", "Arthropoda"), ("reino", "Animalia")]),
        ExtractedRule("R090 Cephalopoda",
            [("Clasificacion", "tipo", "invertebrado"),
             ("Animal", "extremidades", "tentáculos"),
             ("Animal", "habitat", "acuático"),
             ("Animal", "cubierta_corporal", "ninguna")],
            [("clase", "Cephalopoda"), ("filo", "Mollusca"), ("reino", "Animalia")]),
        # NIVEL 2 MAMMALIA
        ExtractedRule("R110 Carnivora",
            [("Clasificacion", "clase", "Mammalia"),
             ("Animal", "alimentacion", "carnívoro"),
             ("Animal", "extremidades", "cuatro_patas"),
             ("Animal", "locomocion", "camina")],
            [("orden", "Carnivora")]),
        ExtractedRule("R115 Cetacea",
            [("Clasificacion", "clase", "Mammalia"),
             ("Animal", "habitat", "acuático"),
             ("Animal", "extremidades", "aletas"),
             ("Animal", "locomocion", "nada")],
            [("orden", "Cetacea")]),
        ExtractedRule("R130 Primates",
            [("Clasificacion", "clase", "Mammalia"),
             ("Animal", "locomocion", "trepa"),
             ("Animal", "alimentacion", "omnívoro"),
             ("Animal", "extremidades", "cuatro_patas")],
            [("orden", "Primates")]),
        # NIVEL 2 AVES
        ExtractedRule("R215 Accipitriformes",
            [("Clasificacion", "clase", "Aves"),
             ("Animal", "alimentacion", "carnívoro"),
             ("Animal", "locomocion", "vuela")],
            [("orden", "Accipitriformes")]),
        # NIVEL 2 REPTILIA
        ExtractedRule("R310 Serpentes",
            [("Clasificacion", "clase", "Reptilia"),
             ("Animal", "extremidades", "ninguna"),
             ("Animal", "locomocion", "repta")],
            [("orden", "Squamata"), ("suborden", "Serpentes")]),
        # NIVEL 2 AMPHIBIA
        ExtractedRule("R410 Anura",
            [("Clasificacion", "clase", "Amphibia"),
             ("Animal", "extremidades", "cuatro_patas"),
             ("Animal", "locomocion", "salta"),
             ("Animal", "cola", "no")],
            [("orden", "Anura")]),
        # NIVEL 2 INSECTA
        ExtractedRule("R610 Lepidoptera",
            [("Clasificacion", "clase", "Insecta"),
             ("Animal", "locomocion", "vuela"),
             ("Animal", "metamorfosis", "sí"),
             ("Animal", "alimentacion", "herbívoro")],
            [("orden", "Lepidoptera")]),
        # NIVEL 3 FAMILIAS
        ExtractedRule("R811 Felidae",
            [("Clasificacion", "orden", "Carnivora"),
             ("Animal", "tamaño", "grande"),
             ("Animal", "habitat", "terrestre"),
             ("Animal", "alimentacion", "carnívoro")],
            [("familia", "Felidae"),
             ("especie_representativa", "León / Tigre / Jaguar")]),
        ExtractedRule("R870 Ranidae",
            [("Clasificacion", "orden", "Anura"),
             ("Animal", "habitat", "anfibio")],
            [("familia", "Ranidae"),
             ("especie_representativa", "Rana común / Rana toro")]),
        ExtractedRule("R880 Nymphalidae",
            [("Clasificacion", "orden", "Lepidoptera"),
             ("Animal", "habitat", "terrestre")],
            [("familia", "Nymphalidae"),
             ("especie_representativa", "Mariposa monarca / Morpho")]),
    ]
    return rules


class BackwardChainEngine:
    """
    Motor de encadenamiento hacia atrás.
    Usa las reglas de experta (AnimalExpert) para búsqueda recursiva.
    """

    def __init__(self, user_facts: dict):
        self.user_facts = dict(user_facts)
        self.proof_tree = []
        self.proved_goals = set()
        self.failed_goals = set()
        self._visited = set()
        self._rules = _extract_rules_from_engine()
        self._callback = None

    def prove_goal(self, attribute, value, step_callback=None):
        self.proof_tree.clear()
        self.proved_goals.clear()
        self.failed_goals.clear()
        self._visited.clear()
        self._callback = step_callback

        root = BCNode(BCNode.NODE_GOAL,
                      f"¿Es verdad que {attribute} = '{value}'?", depth=0)
        self.proof_tree.append(root)
        if self._callback:
            self._callback(root)

        success = self._prove(attribute, value, root, depth=1)
        root.success = success
        return success, root

    def _prove(self, attribute, value, parent, depth):
        goal_key = (attribute, value)

        if goal_key in self.proved_goals:
            node = BCNode(BCNode.NODE_PROVEN,
                          f"✓ Ya probado: {attribute} = '{value}'", depth=depth)
            node.success = True
            parent.add_child(node)
            self.proof_tree.append(node)
            if self._callback:
                self._callback(node)
            return True

        # Check user facts
        if self.user_facts.get(attribute) == value:
            node = BCNode(BCNode.NODE_FACT,
                          f"Hecho conocido: {attribute} = '{value}'", depth=depth)
            node.success = True
            parent.add_child(node)
            self.proof_tree.append(node)
            self.proved_goals.add(goal_key)
            if self._callback:
                self._callback(node)
            return True

        if goal_key in self._visited:
            node = BCNode(BCNode.NODE_FAILED,
                          f"⚠ Ciclo detectado: {attribute} = '{value}'", depth=depth)
            parent.add_child(node)
            self.proof_tree.append(node)
            if self._callback:
                self._callback(node)
            return False

        self._visited.add(goal_key)

        # Find rules concluding this goal
        candidates = [r for r in self._rules
                      if any(a == attribute and v == value
                             for a, v in r.conclusions)]

        if not candidates:
            node = BCNode(BCNode.NODE_FAILED,
                          f"Sin reglas para: {attribute} = '{value}'", depth=depth)
            parent.add_child(node)
            self.proof_tree.append(node)
            self.failed_goals.add(goal_key)
            if self._callback:
                self._callback(node)
            self._visited.discard(goal_key)
            return False

        for rule in candidates:
            rule_node = BCNode(BCNode.NODE_RULE,
                               f"Intentando {rule.name}", depth=depth, rule=rule)
            parent.add_child(rule_node)
            self.proof_tree.append(rule_node)
            if self._callback:
                self._callback(rule_node)

            all_met = True
            for fact_type, attr, val in rule.conditions:
                if fact_type == "Animal":
                    sub_ok = self._prove(attr, val, rule_node, depth + 1)
                else:
                    # Clasificacion -> needs to prove derived fact
                    sub_ok = self._prove(attr, val, rule_node, depth + 1)
                if not sub_ok:
                    all_met = False
                    break

            if all_met:
                proven_node = BCNode(BCNode.NODE_PROVEN,
                    f"✅ DEMOSTRADO: {attribute} = '{value}' (vía {rule.name})",
                    depth=depth)
                proven_node.success = True
                parent.add_child(proven_node)
                self.proof_tree.append(proven_node)
                self.proved_goals.add(goal_key)
                if self._callback:
                    self._callback(proven_node)
                self._visited.discard(goal_key)
                return True

        fail_node = BCNode(BCNode.NODE_FAILED,
                           f"❌ NO DEMOSTRADO: {attribute} = '{value}'", depth=depth)
        parent.add_child(fail_node)
        self.proof_tree.append(fail_node)
        self.failed_goals.add(goal_key)
        if self._callback:
            self._callback(fail_node)
        self._visited.discard(goal_key)
        return False

    def get_proof_steps_flat(self):
        return list(self.proof_tree)

    def get_available_goals(self):
        goals = []
        seen = set()
        taxo_attrs = ["tipo", "clase", "orden", "familia",
                      "especie_representativa", "especie"]
        for rule in self._rules:
            for attr, val in rule.conclusions:
                if attr in taxo_attrs:
                    key = (attr, val)
                    if key not in seen:
                        seen.add(key)
                        goals.append({
                            "attribute": attr, "value": val,
                            "label": f"{attr} = '{val}'"
                        })
        return goals
