# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

"""
Servicio que usa S3 para atender requerimientos de archivos: valida metadatos
contra Process Requirement / Extra Requirement y genera pre-signed URLs.
"""

from __future__ import annotations

import uuid
from collections import defaultdict
from typing import Literal, TypedDict

import frappe
from frappe.utils import add_to_date, now_datetime

from luve_checklist_system.luve_checklist_system.read_models.client_file_upload import (
	FileUploadRequestItem,
)
from luve_checklist_system.luve_checklist_system.services.s3_service import (
	S3ConnectionParams,
	S3Service,
)
from luve_checklist_system.luve_checklist_system.utils.file_size_utils import bytes_to_mb


class PresignedResult(TypedDict):
	"""Resultado por archivo: key, url pre-signed, datos para Upload Token e id del doc creado."""

	key: str
	url: str
	content_type: str
	requirement_type: Literal["process_requirement", "extra_requirement"]
	process_requirement: str | None
	extra_requirement: str | None
	upload_token_id: str


def _parse_allowed_mimetypes(raw: str | None) -> list[str]:
	"""Parsea allowed_mimetypes (Small Text: líneas o comas) a lista normalizada."""
	if not raw or not str(raw).strip():
		return []
	parts = str(raw).replace(",", "\n").splitlines()
	return [p.strip().lower() for p in parts if p.strip()]


def _get_requirement_doc(
	requirement_type: Literal["process_requirement", "extra_requirement"],
	requirement_id: str,
):
	doctype = "Process Requirement" if requirement_type == "process_requirement" else "Extra Requirement"
	if not frappe.db.exists(doctype, requirement_id):
		frappe.throw(
			frappe._("Requerimiento no encontrado: {0}").format(requirement_id),
			frappe.ValidationError,
		)
	return frappe.get_doc(doctype, requirement_id)


def _count_uploads_for_requirement(
	requirement_type: Literal["process_requirement", "extra_requirement"],
	requirement_id: str,
) -> int:
	"""Cuenta Upload Tokens vigentes (pending/uploaded/confirmed) para el requerimiento."""
	field = "process_requirement" if requirement_type == "process_requirement" else "extra_requirement"
	return frappe.db.count(
		"Upload Token",
		filters={
			field: requirement_id,
			"upload_status": ["in", ("pending", "uploaded", "confirmed")],
		},
	)


class ClientFileRequirementsService:
	"""
	Servicio que usa internamente S3Service.
	Valida metadatos de archivo contra Process Requirement / Extra Requirement
	(mime types, tamaño máximo, máximo de archivos) y genera pre-signed URLs.
	"""

	def __init__(
		self,
		*,
		access_key: str,
		secret_key: str,
		bucket: str,
		region: str,
		endpoint_url: str | None = None,
	) -> None:
		self._s3 = S3Service(
			access_key=access_key,
			secret_key=secret_key,
			bucket=bucket,
			region=region,
			endpoint_url=endpoint_url,
		)

	def validate_file_info(
		self,
		item: FileUploadRequestItem,
		current_count_for_requirement: int = 0,
	) -> None:
		"""
		Verifica que el archivo cumpla las reglas del requerimiento:
		mime type permitido, tamaño <= max_file_size_mb, y no superar max_files.
		Lanza frappe.ValidationError si no es válido.
		"""
		requirement_type = item.get("requirement_type") or "process_requirement"
		requirement_id = item.get("requirement_id") or ""
		if not requirement_id:
			frappe.throw(
				frappe._("requirement_id es obligatorio."),
				frappe.ValidationError,
			)

		doc = _get_requirement_doc(requirement_type, requirement_id)

		# MIME type
		allowed = _parse_allowed_mimetypes(doc.allowed_mimetypes)
		if allowed:
			mime = (item.get("mime_type") or "").strip().lower()
			if mime and mime not in allowed:
				frappe.throw(
					frappe._("Tipo MIME no permitido para este requerimiento: {0}. Permitidos: {1}").format(
						mime, ", ".join(allowed)
					),
					frappe.ValidationError,
				)

		# Tamaño máximo (MB)
		max_mb = frappe.utils.flt(doc.max_file_size_mb)
		if max_mb and max_mb > 0:
			size_bytes = frappe.utils.flt(item.get("size") or 0)
			size_mb = bytes_to_mb(size_bytes)
			if size_mb > max_mb:
				frappe.throw(
					frappe._(
						"El archivo supera el tamaño máximo permitido ({0:.2f} MB). Máximo: {1} MB."
					).format(size_mb, max_mb),
					frappe.ValidationError,
				)

		# Máximo de archivos
		max_files = frappe.utils.cint(doc.max_files)
		if max_files and max_files > 0:
			if current_count_for_requirement >= max_files:
				frappe.throw(
					frappe._("Se ha alcanzado el límite de archivos para este requerimiento ({0}).").format(
						max_files
					),
					frappe.ValidationError,
				)

	def attend_process_instance(
		self,
		file_metadata_list: list[FileUploadRequestItem],
		bucket_params: S3ConnectionParams,
		client_access_link_name: str,
		expires_in: int = 3600,
		object_key_prefix: str = "uploads",
	) -> list[PresignedResult]:
		"""
		Valida cada ítem, genera pre-signed URLs y crea los doctypes Upload Token.
		Todo se hace de forma atómica: si algo falla después de empezar a escribir,
		se hace rollback y no se persiste estado inválido.
		"""
		if bucket_params and all(
			bucket_params.get(k) for k in ("access_key", "secret_key", "bucket", "region")
		):
			s3 = S3Service(
				access_key=bucket_params["access_key"],
				secret_key=bucket_params["secret_key"],
				bucket=bucket_params["bucket"],
				region=bucket_params["region"],
				endpoint_url=bucket_params.get("endpoint_url"),
			)
		else:
			s3 = self._s3

		already_added: dict[str, int] = defaultdict(int)
		results: list[PresignedResult] = []

		# Fase 1: validar y generar URLs (sin escribir en DB)
		for item in file_metadata_list:
			requirement_type = item.get("requirement_type") or "process_requirement"
			requirement_id = (item.get("requirement_id") or "").strip()
			name = (item.get("name") or "file").strip()
			mime_type = (item.get("mime_type") or "application/octet-stream").strip()

			existing = _count_uploads_for_requirement(requirement_type, requirement_id)
			current_count = existing + already_added[requirement_id]
			self.validate_file_info(item, current_count_for_requirement=current_count)
			already_added[requirement_id] += 1

			safe_name = name.replace("..", "").lstrip("/")
			object_key = f"{object_key_prefix}/{requirement_id}/{uuid.uuid4().hex}_{safe_name}"

			url = s3.generate_presigned_put(
				object_key=object_key,
				content_type=mime_type,
				expires_in=expires_in,
			)

			results.append(
				PresignedResult(
					key=object_key,
					url=url,
					content_type=mime_type,
					requirement_type=requirement_type,
					process_requirement=requirement_id if requirement_type == "process_requirement" else None,
					extra_requirement=requirement_id if requirement_type == "extra_requirement" else None,
					upload_token_id="",  # se asigna al crear el doc
				)
			)

		# Fase 2: crear todos los Upload Token y commit atómico
		expires_at = add_to_date(now_datetime(), hours=1)
		try:
			for i, presigned in enumerate(results):
				req_type = presigned["requirement_type"]
				payload: dict = {
					"doctype": "Upload Token",
					"token": str(uuid.uuid4()),
					"client_access_link": client_access_link_name,
					"requirement_type": req_type,
					"upload_url": presigned["url"],
					"provider": "S3",
					"object_key": presigned["key"],
					"upload_status": "pending",
					"expires_at": expires_at,
				}
				if req_type == "process_requirement":
					payload["process_requirement"] = presigned.get("process_requirement") or ""
				else:
					payload["extra_requirement"] = presigned.get("extra_requirement") or ""
				doc = frappe.get_doc(payload)
				doc.insert(ignore_permissions=True)
				results[i]["upload_token_id"] = doc.name
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			raise

		return results
