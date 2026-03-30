"""
PARCHE DE COMPATIBILIDAD — experta + Python 3.10+
===================================================
experta y su dependencia 'schema' usan importaciones obsoletas de
collections (Mapping, etc.) que fueron eliminadas en Python 3.10+.
Este módulo aplica el parche ANTES de importar experta.

USO: import knowledge_base.compat   (al inicio de cualquier módulo que use experta)
"""

import collections
import collections.abc

# Restaurar los alias eliminados en Python 3.10+
for _name in ("Mapping", "MutableMapping", "Iterable",
              "MutableSet", "Callable", "Sequence"):
    if not hasattr(collections, _name):
        setattr(collections, _name, getattr(collections.abc, _name))
