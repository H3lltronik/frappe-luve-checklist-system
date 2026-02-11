# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

"""
Read models para el endpoint de solicitud de URLs de subida.

DTOs del request (body del POST): metadatos de archivos que envía el cliente.
"""

from __future__ import annotations

from typing import Literal, TypedDict


class FileUploadRequestItem(TypedDict):
	"""
	Elemento del body del POST: metadatos de un archivo a subir.
	name: nombre del archivo; mime_type: tipo MIME; size: tamaño en bytes;
	requirement_id y requirement_type identifican el requerimiento.
	"""

	name: str
	mime_type: str
	size: float  # bytes
	requirement_id: str
	requirement_type: Literal["process_requirement", "extra_requirement"]
