"""
BASE DE CONOCIMIENTO con EXPERTA (PyKnow)
==========================================
Motor de inferencia basado en la librería experta.
Usa Hechos (Fact) y Reglas (Rule) de experta para
encadenamiento hacia adelante (RETE).
"""

# Parche de compatibilidad Python 3.10+
import knowledge_base.compat  # noqa: F401

import json
import os
from experta import KnowledgeEngine, Rule, Fact, DefFacts, L, P, AS, OR


# ─────────────────────────────────────────────────────────────────────────────
# HECHO ANIMAL: almacena las características del animal
# ─────────────────────────────────────────────────────────────────────────────
class Animal(Fact):
    """Hecho que representa una característica del animal."""
    pass


class Clasificacion(Fact):
    """Hecho que representa un resultado taxonómico inferido."""
    pass


# ─────────────────────────────────────────────────────────────────────────────
# Estructura para traza de inferencia (visualización)
# ─────────────────────────────────────────────────────────────────────────────
class InferenceStep:
    STATUS_FIRED = "DISPARADA"
    STATUS_PARTIAL = "PARCIAL"
    STATUS_SKIPPED = "OMITIDA"

    def __init__(self, rule_name, status, iteration,
                 conditions_desc="", conclusions_desc="",
                 new_facts=None):
        self.rule_name = rule_name
        self.rule_id = rule_name
        self.status = status
        self.iteration = iteration
        self.conditions_desc = conditions_desc
        self.conclusions_desc = conclusions_desc
        self.new_facts = new_facts or []
        # Compatibilidad con GUI existente
        self.rule = type('R', (), {
            'rule_id': rule_name,
            'name': rule_name,
            'full_rule_str': lambda: f"SI {conditions_desc}\nENTONCES {conclusions_desc}",
            'antecedent_str': lambda: conditions_desc,
            'consequent_str': lambda: conclusions_desc,
            'conditions': [],
            'conclusions': [],
        })()
        self.met_conditions = []
        self.unmet_conditions = []

    def __str__(self):
        return f"[Iter {self.iteration}] {self.rule_name} {self.status}"


# ─────────────────────────────────────────────────────────────────────────────
# MOTOR DE INFERENCIA EXPERTA — Encadenamiento hacia adelante
# ─────────────────────────────────────────────────────────────────────────────
class AnimalExpert(KnowledgeEngine):
    """
    Sistema experto taxonómico usando la librería experta.
    Implementa encadenamiento hacia adelante (Forward Chaining).
    """

    def __init__(self):
        super().__init__()
        self.trace = []
        self.fired_rules = []
        self.iteration = 1
        self.inferred = {}  # attr -> value
        self.user_facts = {}  # attr -> value (originales del usuario)
        self._json_rules = []
        self._load_json_animals()

    def _load_json_animals(self):
        json_path = os.path.join(os.path.dirname(__file__), "animals.json")
        try:
            if os.path.exists(json_path):
                with open(json_path, 'r', encoding='utf-8') as f:
                    self._json_rules = json.load(f)
        except Exception:
            self._json_rules = []

    def _log(self, name, conds, concs, new_facts=None):
        step = InferenceStep(name, InferenceStep.STATUS_FIRED,
                             self.iteration, conds, concs, new_facts)
        self.trace.append(step)
        self.fired_rules.append(step.rule)

    def _set(self, attr, val, rule_name, conds_desc):
        if attr not in self.inferred:
            self.inferred[attr] = val
            self.declare(Clasificacion(**{attr: val}))
            self._log(rule_name, conds_desc,
                      f"{attr} = '{val}'", [f"{attr}={val}"])

    # ══════════════════════════════════════════════════════════════════════
    # NIVEL 0: TIPO
    # ══════════════════════════════════════════════════════════════════════
    @Rule(Animal(columna_vertebral="sí"))
    def R001_vertebrado(self):
        self._set("tipo", "vertebrado", "R001 Vertebrado",
                  "columna_vertebral = 'sí'")
        self._set("filo", "Chordata", "R001 Chordata",
                  "columna_vertebral = 'sí'")

    @Rule(Animal(columna_vertebral="no"))
    def R002_invertebrado(self):
        self._set("tipo", "invertebrado", "R002 Invertebrado",
                  "columna_vertebral = 'no'")

    # ══════════════════════════════════════════════════════════════════════
    # NIVEL 1: CLASES VERTEBRADOS
    # ══════════════════════════════════════════════════════════════════════
    @Rule(Clasificacion(tipo="vertebrado"),
          Animal(cubierta_corporal="pelaje"),
          Animal(temperatura="homeotermo"))
    def R010_mammalia_pelaje(self):
        self._set("clase", "Mammalia", "R010 Mammalia (pelaje)",
                  "tipo=vertebrado, cubierta=pelaje, temp=homeotermo")
        self._set("reino", "Animalia", "R010", "")
        self._set("subfilo", "Vertebrata", "R010", "")

    @Rule(Clasificacion(tipo="vertebrado"),
          Animal(amamanta_crias="sí"),
          Animal(temperatura="homeotermo"))
    def R011_mammalia_lactancia(self):
        self._set("clase", "Mammalia", "R011 Mammalia (lactancia)",
                  "tipo=vertebrado, amamanta=sí, temp=homeotermo")
        self._set("reino", "Animalia", "R011", "")
        self._set("subfilo", "Vertebrata", "R011", "")

    @Rule(Clasificacion(tipo="vertebrado"),
          Animal(cubierta_corporal="plumas"),
          Animal(temperatura="homeotermo"))
    def R020_aves(self):
        self._set("clase", "Aves", "R020 Aves",
                  "tipo=vertebrado, cubierta=plumas, temp=homeotermo")
        self._set("reino", "Animalia", "R020", "")
        self._set("subfilo", "Vertebrata", "R020", "")

    @Rule(Clasificacion(tipo="vertebrado"),
          Animal(cubierta_corporal="escamas"),
          Animal(temperatura="poiquilotermo"),
          Animal(respiracion="pulmonar"),
          Animal(reproduccion="ovíparo"))
    def R030_reptilia(self):
        self._set("clase", "Reptilia", "R030 Reptilia",
                  "escamas, poiquilotermo, pulmonar, ovíparo")
        self._set("reino", "Animalia", "R030", "")
        self._set("subfilo", "Vertebrata", "R030", "")

    @Rule(Clasificacion(tipo="vertebrado"),
          Animal(cubierta_corporal="piel_desnuda"),
          Animal(temperatura="poiquilotermo"),
          Animal(metamorfosis="sí"))
    def R040_amphibia(self):
        self._set("clase", "Amphibia", "R040 Amphibia",
                  "piel_desnuda, poiquilotermo, metamorfosis=sí")
        self._set("reino", "Animalia", "R040", "")
        self._set("subfilo", "Vertebrata", "R040", "")

    @Rule(Clasificacion(tipo="vertebrado"),
          Animal(cubierta_corporal="escamas"),
          Animal(temperatura="poiquilotermo"),
          Animal(respiracion="branquial"),
          Animal(habitat="acuático"),
          Animal(extremidades="aletas"))
    def R050_actinopterygii(self):
        self._set("clase", "Actinopterygii", "R050 Pez Óseo",
                  "escamas, poiquilotermo, branquial, acuático, aletas")
        self._set("reino", "Animalia", "R050", "")
        self._set("subfilo", "Vertebrata", "R050", "")

    @Rule(Clasificacion(tipo="vertebrado"),
          Animal(temperatura="poiquilotermo"),
          Animal(respiracion="branquial"),
          Animal(habitat="acuático"),
          Animal(ambiente_acuatico="marino"),
          Animal(extremidades="aletas"),
          Animal(cubierta_corporal="piel_desnuda"))
    def R055_chondrichthyes(self):
        self._set("clase", "Chondrichthyes", "R055 Pez Cartilaginoso",
                  "poiquilotermo, branquial, acuático, marino, piel_desnuda")
        self._set("reino", "Animalia", "R055", "")
        self._set("subfilo", "Vertebrata", "R055", "")

    # ══════════════════════════════════════════════════════════════════════
    # NIVEL 1: CLASES INVERTEBRADOS
    # ══════════════════════════════════════════════════════════════════════
    @Rule(Clasificacion(tipo="invertebrado"),
          Animal(extremidades="seis_patas"),
          Animal(cubierta_corporal="exoesqueleto"),
          Animal(antenas="sí"))
    def R060_insecta(self):
        self._set("clase", "Insecta", "R060 Insecta",
                  "invertebrado, 6 patas, exoesqueleto, antenas")
        self._set("filo", "Arthropoda", "R060", "")
        self._set("reino", "Animalia", "R060", "")

    @Rule(Clasificacion(tipo="invertebrado"),
          Animal(extremidades="ocho_patas"),
          Animal(cubierta_corporal="exoesqueleto"),
          Animal(antenas="no"))
    def R070_arachnida(self):
        self._set("clase", "Arachnida", "R070 Arachnida",
                  "invertebrado, 8 patas, exoesqueleto, sin antenas")
        self._set("filo", "Arthropoda", "R070", "")
        self._set("reino", "Animalia", "R070", "")

    @Rule(Clasificacion(tipo="invertebrado"),
          Animal(extremidades="diez_o_más_patas"),
          Animal(cubierta_corporal="exoesqueleto"),
          Animal(antenas="sí"),
          Animal(habitat="acuático"))
    def R080_malacostraca(self):
        self._set("clase", "Malacostraca", "R080 Crustáceos",
                  "invertebrado, 10+ patas, exoesqueleto, antenas, acuático")
        self._set("filo", "Arthropoda", "R080", "")
        self._set("reino", "Animalia", "R080", "")

    @Rule(Clasificacion(tipo="invertebrado"),
          Animal(extremidades="tentáculos"),
          Animal(habitat="acuático"),
          Animal(cubierta_corporal="ninguna"))
    def R090_cephalopoda(self):
        self._set("clase", "Cephalopoda", "R090 Cefalópodos",
                  "invertebrado, tentáculos, acuático, sin cubierta")
        self._set("filo", "Mollusca", "R090", "")
        self._set("reino", "Animalia", "R090", "")

    @Rule(Clasificacion(tipo="invertebrado"),
          Animal(cubierta_corporal="concha"),
          Animal(extremidades="ninguna"))
    def R095_gastropoda(self):
        self._set("clase", "Gastropoda", "R095 Gasterópodos",
                  "invertebrado, concha, sin patas")
        self._set("filo", "Mollusca", "R095", "")
        self._set("reino", "Animalia", "R095", "")

    @Rule(Clasificacion(tipo="invertebrado"),
          Animal(extremidades="muchas_patas"),
          Animal(cubierta_corporal="exoesqueleto"),
          Animal(antenas="sí"),
          Animal(habitat="terrestre"))
    def R097_myriapoda(self):
        self._set("clase", "Myriapoda", "R097 Miriápodos",
                  "invertebrado, muchas patas, exoesqueleto, terrestre")
        self._set("filo", "Arthropoda", "R097", "")
        self._set("reino", "Animalia", "R097", "")

    # ══════════════════════════════════════════════════════════════════════
    # NIVEL 2: ÓRDENES MAMMALIA
    # ══════════════════════════════════════════════════════════════════════
    @Rule(Clasificacion(clase="Mammalia"),
          Animal(alimentacion="carnívoro"),
          Animal(extremidades="cuatro_patas"),
          Animal(locomocion="camina"))
    def R110_carnivora(self):
        self._set("orden", "Carnivora", "R110 Carnivora",
                  "Mammalia, carnívoro, 4 patas, camina")

    @Rule(Clasificacion(clase="Mammalia"),
          Animal(habitat="acuático"),
          Animal(extremidades="aletas"),
          Animal(locomocion="nada"))
    def R115_cetacea(self):
        self._set("orden", "Cetacea", "R115 Cetacea",
                  "Mammalia, acuático, aletas, nada")

    @Rule(Clasificacion(clase="Mammalia"),
          Animal(locomocion="vuela"))
    def R120_chiroptera(self):
        self._set("orden", "Chiroptera", "R120 Chiroptera",
                  "Mammalia, vuela")

    @Rule(Clasificacion(clase="Mammalia"),
          Animal(tamaño="pequeño"),
          Animal(alimentacion="herbívoro"),
          Animal(extremidades="cuatro_patas"))
    def R125_rodentia(self):
        self._set("orden", "Rodentia", "R125 Rodentia",
                  "Mammalia, pequeño, herbívoro, 4 patas")

    @Rule(Clasificacion(clase="Mammalia"),
          Animal(locomocion="trepa"),
          Animal(alimentacion="omnívoro"),
          Animal(extremidades="cuatro_patas"))
    def R130_primates(self):
        self._set("orden", "Primates", "R130 Primates",
                  "Mammalia, trepa, omnívoro, 4 patas")

    @Rule(Clasificacion(clase="Mammalia"),
          Animal(tamaño="grande"),
          Animal(extremidades="cuatro_patas"),
          Animal(alimentacion="herbívoro"),
          Animal(locomocion="camina"),
          Animal(habitat="terrestre"))
    def R135_perissodactyla(self):
        self._set("orden", "Perissodactyla", "R135 Perissodactyla",
                  "Mammalia, grande, 4 patas, herbívoro, terrestre")

    @Rule(Clasificacion(clase="Mammalia"),
          Animal(tamaño="mediano"),
          Animal(extremidades="cuatro_patas"),
          Animal(alimentacion="herbívoro"),
          Animal(locomocion="camina"))
    def R140_artiodactyla(self):
        self._set("orden", "Artiodactyla", "R140 Artiodactyla",
                  "Mammalia, mediano, 4 patas, herbívoro, camina")

    @Rule(Clasificacion(clase="Mammalia"),
          Animal(tamaño="muy_grande"),
          Animal(extremidades="cuatro_patas"),
          Animal(alimentacion="herbívoro"))
    def R145_proboscidea(self):
        self._set("orden", "Proboscidea", "R145 Proboscidea",
                  "Mammalia, muy grande, 4 patas, herbívoro")

    @Rule(Clasificacion(clase="Mammalia"),
          Animal(habitat="acuático"),
          Animal(alimentacion="herbívoro"),
          Animal(locomocion="nada"))
    def R150_sirenia(self):
        self._set("orden", "Sirenia", "R150 Sirenia",
                  "Mammalia, acuático, herbívoro, nada")

    @Rule(Clasificacion(clase="Mammalia"),
          Animal(tamaño="pequeño"),
          Animal(locomocion="salta"),
          Animal(alimentacion="herbívoro"))
    def R155_lagomorpha(self):
        self._set("orden", "Lagomorpha", "R155 Lagomorpha",
                  "Mammalia, pequeño, salta, herbívoro")

    @Rule(Clasificacion(clase="Mammalia"),
          Animal(habitat="anfibio"),
          Animal(alimentacion="carnívoro"),
          Animal(locomocion="nada"))
    def R160_pinnipedia(self):
        self._set("orden", "Pinnipedia", "R160 Pinnipedia",
                  "Mammalia, anfibio, carnívoro, nada")

    @Rule(Clasificacion(clase="Mammalia"),
          Animal(reproduccion="ovíparo"),
          Animal(extremidades="cuatro_patas"))
    def R165_monotremata(self):
        self._set("orden", "Monotremata", "R165 Monotremata",
                  "Mammalia, ovíparo, 4 patas")

    # ══════════════════════════════════════════════════════════════════════
    # NIVEL 2: ÓRDENES AVES
    # ══════════════════════════════════════════════════════════════════════
    @Rule(Clasificacion(clase="Aves"),
          Animal(tamaño="pequeño"),
          Animal(locomocion="vuela"),
          Animal(extremidades="dos_patas"))
    def R210_passeriformes(self):
        self._set("orden", "Passeriformes", "R210 Passeriformes",
                  "Aves, pequeño, vuela, 2 patas")

    @Rule(Clasificacion(clase="Aves"),
          Animal(alimentacion="carnívoro"),
          Animal(locomocion="vuela"))
    def R215_accipitriformes(self):
        self._set("orden", "Accipitriformes", "R215 Rapaces",
                  "Aves, carnívoro, vuela")

    @Rule(Clasificacion(clase="Aves"),
          Animal(habitat="acuático"),
          Animal(locomocion="nada"),
          Animal(extremidades="aletas"))
    def R220_sphenisciformes(self):
        self._set("orden", "Sphenisciformes", "R220 Pingüinos",
                  "Aves, acuático, nada, aletas")

    @Rule(Clasificacion(clase="Aves"),
          Animal(alimentacion="herbívoro"),
          Animal(locomocion="vuela"),
          Animal(tamaño="pequeño"))
    def R225_psittaciformes(self):
        self._set("orden", "Psittaciformes", "R225 Loros",
                  "Aves, herbívoro, vuela, pequeño")

    @Rule(Clasificacion(clase="Aves"),
          Animal(tamaño="muy_grande"),
          Animal(locomocion="camina"),
          Animal(extremidades="dos_patas"))
    def R230_struthioniformes(self):
        self._set("orden", "Struthioniformes", "R230 Avestruz",
                  "Aves, muy grande, camina, 2 patas")

    @Rule(Clasificacion(clase="Aves"),
          Animal(habitat="anfibio"),
          Animal(alimentacion="omnívoro"),
          Animal(locomocion="nada"))
    def R240_anseriformes(self):
        self._set("orden", "Anseriformes", "R240 Patos/Gansos",
                  "Aves, anfibio, omnívoro, nada")

    # ══════════════════════════════════════════════════════════════════════
    # NIVEL 2: ÓRDENES REPTILIA
    # ══════════════════════════════════════════════════════════════════════
    @Rule(Clasificacion(clase="Reptilia"),
          Animal(extremidades="ninguna"),
          Animal(locomocion="repta"))
    def R310_serpentes(self):
        self._set("orden", "Squamata", "R310 Serpientes",
                  "Reptilia, sin patas, repta")
        self._set("suborden", "Serpentes", "R310", "")

    @Rule(Clasificacion(clase="Reptilia"),
          Animal(extremidades="cuatro_patas"),
          Animal(locomocion="repta"))
    def R315_sauria(self):
        self._set("orden", "Squamata", "R315 Lagartos",
                  "Reptilia, 4 patas, repta")
        self._set("suborden", "Sauria", "R315", "")

    @Rule(Clasificacion(clase="Reptilia"),
          Animal(habitat="anfibio"),
          Animal(extremidades="cuatro_patas"),
          Animal(tamaño="grande"))
    def R320_crocodilia(self):
        self._set("orden", "Crocodilia", "R320 Cocodrilianos",
                  "Reptilia, anfibio, 4 patas, grande")

    @Rule(Clasificacion(clase="Reptilia"),
          Animal(cubierta_adicional="caparazón"))
    def R325_testudines(self):
        self._set("orden", "Testudines", "R325 Tortugas",
                  "Reptilia, caparazón")

    # ══════════════════════════════════════════════════════════════════════
    # NIVEL 2: ÓRDENES AMPHIBIA
    # ══════════════════════════════════════════════════════════════════════
    @Rule(Clasificacion(clase="Amphibia"),
          Animal(extremidades="cuatro_patas"),
          Animal(locomocion="salta"),
          Animal(cola="no"))
    def R410_anura(self):
        self._set("orden", "Anura", "R410 Ranas/Sapos",
                  "Amphibia, 4 patas, salta, sin cola")

    @Rule(Clasificacion(clase="Amphibia"),
          Animal(extremidades="cuatro_patas"),
          Animal(cola="sí"))
    def R415_urodela(self):
        self._set("orden", "Urodela", "R415 Salamandras",
                  "Amphibia, 4 patas, con cola")

    # ══════════════════════════════════════════════════════════════════════
    # NIVEL 2: ÓRDENES PECES
    # ══════════════════════════════════════════════════════════════════════
    @Rule(Clasificacion(clase="Actinopterygii"),
          Animal(ambiente_acuatico="marino"),
          Animal(alimentacion="carnívoro"))
    def R510_perciformes(self):
        self._set("orden", "Perciformes", "R510 Perciformes",
                  "Actinopterygii, marino, carnívoro")

    @Rule(Clasificacion(clase="Actinopterygii"),
          Animal(ambiente_acuatico="agua_dulce"))
    def R515_cypriniformes(self):
        self._set("orden", "Cypriniformes", "R515 Cipriniformes",
                  "Actinopterygii, agua dulce")

    @Rule(Clasificacion(clase="Chondrichthyes"),
          Animal(tamaño="grande"),
          Animal(alimentacion="carnívoro"))
    def R525_selachimorpha(self):
        self._set("orden", "Selachimorpha", "R525 Tiburones",
                  "Chondrichthyes, grande, carnívoro")
        self._set("especie_representativa", "Tiburón", "R525", "")

    # ══════════════════════════════════════════════════════════════════════
    # NIVEL 2: ÓRDENES INSECTA
    # ══════════════════════════════════════════════════════════════════════
    @Rule(Clasificacion(clase="Insecta"),
          Animal(locomocion="vuela"),
          Animal(metamorfosis="sí"),
          Animal(alimentacion="herbívoro"))
    def R610_lepidoptera(self):
        self._set("orden", "Lepidoptera", "R610 Mariposas",
                  "Insecta, vuela, metamorfosis, herbívoro")

    @Rule(Clasificacion(clase="Insecta"),
          Animal(cubierta_adicional="élitros"),
          Animal(locomocion="camina"))
    def R615_coleoptera(self):
        self._set("orden", "Coleoptera", "R615 Escarabajos",
                  "Insecta, élitros, camina")

    @Rule(Clasificacion(clase="Insecta"),
          Animal(locomocion="vuela"),
          Animal(alimentacion="omnívoro"),
          Animal(metamorfosis="sí"))
    def R620_hymenoptera(self):
        self._set("orden", "Hymenoptera", "R620 Himenópteros",
                  "Insecta, vuela, omnívoro, metamorfosis")

    @Rule(Clasificacion(clase="Insecta"),
          Animal(locomocion="salta"),
          Animal(alimentacion="herbívoro"))
    def R630_orthoptera(self):
        self._set("orden", "Orthoptera", "R630 Ortópteros",
                  "Insecta, salta, herbívoro")

    @Rule(Clasificacion(clase="Insecta"),
          Animal(locomocion="camina"),
          Animal(alimentacion="omnívoro"),
          Animal(metamorfosis="no"))
    def R640_blattodea(self):
        self._set("orden", "Blattodea", "R640 Cucarachas",
                  "Insecta, camina, omnívoro, sin metamorfosis")

    # ══════════════════════════════════════════════════════════════════════
    # NIVEL 2: ÓRDENES ARACHNIDA
    # ══════════════════════════════════════════════════════════════════════
    @Rule(Clasificacion(clase="Arachnida"),
          Animal(habitat="terrestre"),
          Animal(alimentacion="carnívoro"),
          Animal(produce_seda="sí"))
    def R710_araneae(self):
        self._set("orden", "Araneae", "R710 Arañas",
                  "Arachnida, terrestre, carnívoro, seda")

    @Rule(Clasificacion(clase="Arachnida"),
          Animal(cola="sí"),
          Animal(alimentacion="carnívoro"))
    def R715_scorpiones(self):
        self._set("orden", "Scorpiones", "R715 Escorpiones",
                  "Arachnida, cola, carnívoro")

    @Rule(Clasificacion(clase="Arachnida"),
          Animal(tamaño="pequeño"),
          Animal(habitat="terrestre"),
          Animal(cola="no"))
    def R720_acari(self):
        self._set("orden", "Acari", "R720 Ácaros",
                  "Arachnida, pequeño, terrestre, sin cola")

    # ══════════════════════════════════════════════════════════════════════
    # NIVEL 3: FAMILIAS
    # ══════════════════════════════════════════════════════════════════════
    @Rule(Clasificacion(orden="Carnivora"),
          Animal(tamaño="grande"),
          Animal(habitat="terrestre"),
          Animal(alimentacion="carnívoro"))
    def R811_felidae_grande(self):
        self._set("familia", "Felidae", "R811 Grandes Felinos",
                  "Carnivora, grande, terrestre, carnívoro")
        self._set("especie_representativa", "León / Tigre / Jaguar",
                  "R811", "")

    @Rule(Clasificacion(orden="Carnivora"),
          Animal(tamaño="mediano"),
          Animal(habitat="terrestre"),
          Animal(alimentacion="omnívoro"))
    def R815_canidae(self):
        self._set("familia", "Canidae", "R815 Cánidos",
                  "Carnivora, mediano, terrestre, omnívoro")
        self._set("especie_representativa", "Perro / Lobo / Zorro",
                  "R815", "")

    @Rule(Clasificacion(orden="Carnivora"),
          Animal(tamaño="grande"),
          Animal(alimentacion="omnívoro"))
    def R820_ursidae(self):
        self._set("familia", "Ursidae", "R820 Osos",
                  "Carnivora, grande, omnívoro")
        self._set("especie_representativa", "Oso pardo / Oso polar",
                  "R820", "")

    @Rule(Clasificacion(orden="Carnivora"),
          Animal(tamaño="pequeño"),
          Animal(alimentacion="carnívoro"))
    def R825_mustelidae(self):
        self._set("familia", "Mustelidae", "R825 Mustélidos",
                  "Carnivora, pequeño, carnívoro")
        self._set("especie_representativa", "Comadreja / Nutria",
                  "R825", "")

    @Rule(Clasificacion(orden="Cetacea"),
          Animal(tamaño="mediano"),
          Animal(alimentacion="carnívoro"))
    def R830_delphinidae(self):
        self._set("familia", "Delphinidae", "R830 Delfines",
                  "Cetacea, mediano, carnívoro")
        self._set("especie_representativa", "Delfín / Orca", "R830", "")

    @Rule(Clasificacion(orden="Cetacea"),
          Animal(tamaño="muy_grande"),
          Animal(alimentacion="filtrador"))
    def R831_balaenidae(self):
        self._set("familia", "Balaenidae", "R831 Ballenas",
                  "Cetacea, muy grande, filtrador")
        self._set("especie_representativa", "Ballena azul / Ballena jorobada",
                  "R831", "")

    @Rule(Clasificacion(orden="Primates"),
          Animal(tamaño="mediano"))
    def R840_hominidae(self):
        self._set("familia", "Hominidae", "R840 Homínidos",
                  "Primates, mediano")
        self._set("especie_representativa", "Humano / Chimpancé / Gorila",
                  "R840", "")

    @Rule(Clasificacion(orden="Rodentia"),
          Animal(tamaño="pequeño"),
          Animal(habitat="terrestre"))
    def R845_muridae(self):
        self._set("familia", "Muridae", "R845 Múridos",
                  "Rodentia, pequeño, terrestre")
        self._set("especie_representativa", "Ratón / Rata / Hámster",
                  "R845", "")

    @Rule(Clasificacion(orden="Accipitriformes"),
          OR(Animal(tamaño="grande"), Animal(tamaño="muy_grande")))
    def R850_accipitridae(self):
        self._set("familia", "Accipitridae", "R850 Águilas/Cóndores",
                  "Accipitriformes, grande o muy grande")
        self._set("especie_representativa", "Águila / Buitre / Cóndor",
                  "R850", "")

    @Rule(Clasificacion(suborden="Serpentes"),
          Animal(veneno="sí"))
    def R860_viperidae(self):
        self._set("familia", "Viperidae", "R860 Víboras",
                  "Serpentes, venenoso")
        self._set("especie_representativa", "Víbora / Cascabel / Mamba",
                  "R860", "")

    @Rule(Clasificacion(suborden="Serpentes"),
          Animal(tamaño="grande"),
          Animal(veneno="no"))
    def R861_boidae(self):
        self._set("familia", "Boidae", "R861 Boas",
                  "Serpentes, grande, no venenosa")
        self._set("especie_representativa", "Boa / Pitón / Anaconda",
                  "R861", "")

    @Rule(Clasificacion(orden="Crocodilia"),
          Animal(ambiente_acuatico="agua_dulce"))
    def R865_crocodylidae(self):
        self._set("familia", "Crocodylidae", "R865 Cocodrílidos",
                  "Crocodilia, agua dulce")
        self._set("especie_representativa", "Cocodrilo / Caimán",
                  "R865", "")

    @Rule(Clasificacion(orden="Anura"),
          Animal(habitat="anfibio"))
    def R870_ranidae(self):
        self._set("familia", "Ranidae", "R870 Ranas",
                  "Anura, anfibio")
        self._set("especie_representativa", "Rana común / Rana toro",
                  "R870", "")

    @Rule(Clasificacion(orden="Anura"),
          Animal(habitat="terrestre"))
    def R871_bufonidae(self):
        self._set("familia", "Bufonidae", "R871 Sapos",
                  "Anura, terrestre")
        self._set("especie_representativa", "Sapo común / Sapo de caña",
                  "R871", "")

    @Rule(Clasificacion(orden="Urodela"),
          Animal(habitat="acuático"))
    def R875_ambystomatidae(self):
        self._set("familia", "Ambystomatidae", "R875 Axolotl",
                  "Urodela, acuático")
        self._set("especie_representativa", "Axolotl", "R875", "")

    @Rule(Clasificacion(orden="Lepidoptera"),
          Animal(habitat="terrestre"))
    def R880_nymphalidae(self):
        self._set("familia", "Nymphalidae", "R880 Mariposas",
                  "Lepidoptera, terrestre")
        self._set("especie_representativa", "Mariposa monarca / Morpho",
                  "R880", "")

    @Rule(Clasificacion(orden="Hymenoptera"),
          Animal(locomocion="vuela"))
    def R885_apidae(self):
        self._set("familia", "Apidae", "R885 Abejas",
                  "Hymenoptera, vuela")
        self._set("especie_representativa", "Abeja melífera", "R885", "")

    @Rule(Clasificacion(orden="Hymenoptera"),
          Animal(locomocion="camina"),
          Animal(tamaño="pequeño"))
    def R890_formicidae(self):
        self._set("familia", "Formicidae", "R890 Hormigas",
                  "Hymenoptera, camina, pequeño")
        self._set("especie_representativa", "Hormiga cortadora", "R890", "")

    # ══════════════════════════════════════════════════════════════════════
    # MÉTODO para inferencia de especies desde JSON (post-run)
    # ══════════════════════════════════════════════════════════════════════
    def match_json_species(self):
        """Después de run(), busca especies del JSON que coincidan estrictamente, evitando contradicciones tipo Quimera."""
        matched_species = []
        all_facts = {**self.user_facts, **self.inferred}

        for item in self._json_rules:
            conds = item.get("condiciones", {})
            # 1. Comprobar que los requisitos explicitos del animal estan incluidos en lo ingresado
            if all(all_facts.get(k) == v for k, v in conds.items()):
                
                # 2. Prevención de contradicciones: 
                # Si el usuario mezcló "plumas" (Aves) y "amamanta" (Mammalia) la clase final de la regla
                # pude chocar con la del JSON. Creamos un micro-motor para descubrir la taxonomía base del animal del JSON.
                test_engine = AnimalExpert()
                test_engine._json_rules = [] # No nos importa el json recursivo
                test_engine.reset()
                for attr, value in conds.items():
                    test_engine.declare(Animal(**{attr: value}))
                test_engine.run()
                
                # Comparamos la taxonomía nativa del animal vs la impuesta por la quimera del usuario
                es_contradictorio = False
                for tax_level in ["tipo", "clase", "orden", "familia"]:
                    # Si ambos motores determinaron un valor taxonómico, debe coincidir.
                    if tax_level in test_engine.inferred and tax_level in self.inferred:
                        if test_engine.inferred[tax_level] != self.inferred[tax_level]:
                            es_contradictorio = True
                            break
                            
                if not es_contradictorio:
                    matched_species.append(item["nombre"])
                    self._log(f"ESP_{item['id']} {item['nombre']}",
                              ", ".join(f"{k}={v}" for k, v in conds.items()),
                              f"especie = '{item['nombre']}'",
                              [f"especie={item['nombre']}"])

        if matched_species:
            self.inferred["especie"] = " / ".join(matched_species)
        return matched_species


# ─────────────────────────────────────────────────────────────────────────────
# FUNCIÓN PRINCIPAL: ejecutar inferencia
# ─────────────────────────────────────────────────────────────────────────────
def run_forward_inference(user_facts: dict):
    """
    Ejecuta el encadenamiento hacia adelante con experta.

    Args:
        user_facts: dict de {atributo: valor} del usuario

    Returns:
        (engine, result_dict, trace, fired_rules)
    """
    engine = AnimalExpert()
    engine.user_facts = dict(user_facts)
    engine.reset()

    # Declarar hechos del usuario
    for attr, value in user_facts.items():
        engine.declare(Animal(**{attr: value}))

    # Ejecutar inferencia (encadenamiento hacia adelante via RETE)
    engine.run()

    # Post-process: match JSON species
    engine.match_json_species()

    # Construir resultado
    result = dict(engine.inferred)
    return engine, result, engine.trace, engine.fired_rules
