# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

"""
Utilidades para convertir tamaños de archivo entre prefijos (B, KB, MB, GB, TB).
"""

from __future__ import annotations

from typing import Literal

SizePrefix = Literal["B", "KB", "MB", "GB", "TB"]

# Factor respecto a bytes (1 KB = 1024 B, etc.)
_FACTOR_TO_BYTES: dict[SizePrefix, float] = {
	"B": 1,
	"KB": 1024,
	"MB": 1024 * 1024,
	"GB": 1024**3,
	"TB": 1024**4,
}


def to_bytes(value: float, from_prefix: SizePrefix) -> float:
	"""Convierte un valor desde el prefijo dado a bytes."""
	return value * _FACTOR_TO_BYTES[from_prefix]


def to_kb(value: float, from_prefix: SizePrefix) -> float:
	"""Convierte un valor al prefijo KB."""
	return _convert(value, from_prefix, "KB")


def to_mb(value: float, from_prefix: SizePrefix) -> float:
	"""Convierte un valor al prefijo MB."""
	return _convert(value, from_prefix, "MB")


def to_gb(value: float, from_prefix: SizePrefix) -> float:
	"""Convierte un valor al prefijo GB."""
	return _convert(value, from_prefix, "GB")


def to_tb(value: float, from_prefix: SizePrefix) -> float:
	"""Convierte un valor al prefijo TB."""
	return _convert(value, from_prefix, "TB")


def _convert(value: float, from_prefix: SizePrefix, to_prefix: SizePrefix) -> float:
	"""Convierte un valor de un prefijo a otro (vía bytes)."""
	bytes_val = to_bytes(value, from_prefix)
	return bytes_val / _FACTOR_TO_BYTES[to_prefix]


def bytes_to_mb(size_bytes: float) -> float:
	"""Convierte tamaño en bytes a MB."""
	return size_bytes / _FACTOR_TO_BYTES["MB"]


def mb_to_bytes(size_mb: float) -> float:
	"""Convierte tamaño en MB a bytes."""
	return size_mb * _FACTOR_TO_BYTES["MB"]
