"""
BASE DE HECHOS — Compatibilidad
================================
Re-exporta las clases de compat desde forward_engine.
"""
from knowledge_base.forward_engine import FactCompat as Fact, FactBaseCompat as FactBase

__all__ = ['Fact', 'FactBase']
