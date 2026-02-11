# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

"""
Read model y lógica de mapeo para Client Access.

Tipos (TypedDict) y funciones para construir el payload que consume la SPA;
desacoplado del schema interno (UnifiedRequirement).
"""

from __future__ import annotations

from typing import Literal, TypedDict

import frappe

from luve_checklist_system.luve_checklist_system.mapper import UnifiedRequirement


class ClientInfo(TypedDict):
	"""Datos de cliente expuestos a la SPA."""

	name: str
	client_name: str
	email: str | None
	mobile: str | None


class ClientRequirementReadModel(TypedDict):
	"""
	Requirement expuesto a la SPA. Es un read model derivado de UnifiedRequirement
	pero desacoplado del schema interno.
	"""

	id: str
	kind: Literal["ordinary", "extra"]
	title: str
	description: str | None
	document_type: str | None
	required: bool
	due_date: str | None
	max_files: int | None
	max_file_size_mb: float | None
	allowed_mimetypes: str | None


class CensoredClientNameResult(TypedDict):
	"""Respuesta con el nombre del cliente censurado (solo si el token es válido)."""

	client_name: str


class OnboardingDataResult(TypedDict):
	"""Datos de onboarding para la SPA: cliente censurado, marca y banner."""

	client_name: str
	company_name: str
	logo: str
	banner_img: str


class ClientAccessReadModel(TypedDict):
	"""Payload que consume la SPA para mostrar el acceso del cliente al proceso."""

	assignment_id: str
	assignment_name: str
	client: ClientInfo
	requirements: list[ClientRequirementReadModel]


def build_client_info(client_name: str) -> ClientInfo | None:
	"""Construye ClientInfo desde Checklist Client por nombre. Retorna None si no existe."""
	if not client_name:
		return None
	row = frappe.db.get_value(
		"Checklist Client",
		client_name,
		["name", "client_name", "email", "mobile"],
		as_dict=True,
	)
	if not row:
		return None
	return {
		"name": row["name"] or "",
		"client_name": row["client_name"] or "",
		"email": row.get("email"),
		"mobile": row.get("mobile"),
	}


def map_unified_to_client_requirement(
	req: UnifiedRequirement,
) -> ClientRequirementReadModel:
	"""
	Mapea un UnifiedRequirement (schema interno) al read model expuesto por
	la API pública de Client Access.
	"""
	return {
		"id": req["requirement_id"],
		"kind": req["requirement_type"],
		"title": req["title"],
		"description": req.get("description"),
		"document_type": req.get("document_type"),
		"required": bool(req.get("required")),
		"due_date": req.get("due_date"),
		"max_files": req.get("max_files"),
		"max_file_size_mb": req.get("max_file_size_mb"),
		"allowed_mimetypes": req.get("allowed_mimetypes"),
	}
