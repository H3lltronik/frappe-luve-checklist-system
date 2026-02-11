# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

"""
Utilidades puras para nombres de cliente (censura, formateo).
Sin dependencias de frappe ni base de datos.
"""

from __future__ import annotations

MASK = "****"


def censor_client_name(full_name: str) -> str:
	"""
	Oculta el nombre mostrando solo las dos primeras letras de cada palabra
	y cuatro asteriscos por palabra. Ej: "Carlos Gonzalez" -> "Ca**** Go****".
	:param full_name: Nombre completo del cliente.
	:return: Nombre censurado (2 letras + **** por palabra).
	"""
	if not full_name or not str(full_name).strip():
		return ""
	parts = str(full_name).strip().split()
	return " ".join(_censor_word(w) for w in parts if w)


def _censor_word(word: str) -> str:
	"""Primeras 2 caracteres del segmento + cuatro asteriscos."""
	prefix = word[:2] if len(word) >= 2 else (word or "")
	return f"{prefix}{MASK}"
