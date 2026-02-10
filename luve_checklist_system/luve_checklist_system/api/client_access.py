# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

"""
API para Client Access Link: la SPA envía el token y obtiene datos del proceso
(asignación, cliente, requerimientos unificados) sin login.
"""

from __future__ import annotations

from typing import Any, TypedDict

import frappe
from frappe.utils import now_datetime

from luve_checklist_system.luve_checklist_system.mapper import (
	UnifiedRequirement,
	get_unified_requirements,
)


class _ClientInfo(TypedDict):
	name: str
	client_name: str
	email: str | None
	mobile: str | None


class _ClientAccessPayload(TypedDict):
	assignment_name: str
	client: _ClientInfo
	requirements: list[UnifiedRequirement]


def _build_client_info(client_name: str) -> _ClientInfo | None:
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


@frappe.whitelist(allow_guest=True)
def get_client_access_data(token: str) -> _ClientAccessPayload | dict[str, Any]:
	"""
	Obtiene los datos del proceso asociado a un Client Access Link por token.
	La SPA envía el token (p. ej. en query string) y recibe el nombre de la asignación,
	el cliente y los requerimientos (ordinarios + extra) en formato unificado.

	Validaciones: link activo, no expirado, y límite de usos no superado.
	En cada uso exitoso se incrementa used_count y se actualiza last_used_at.
	"""
	if not token or not str(token).strip():
		frappe.throw(frappe._("Token requerido."), frappe.ValidationError)

	cal_name = frappe.db.get_value(
		"Client Access Link",
		{"token": str(token).strip(), "is_active": 1},
		"name",
	)
	if not cal_name:
		frappe.throw(frappe._("Enlace no encontrado o inactivo."), frappe.ValidationError)

	cal = frappe.get_doc("Client Access Link", cal_name)

	if cal.expires_at and frappe.utils.get_datetime(cal.expires_at) < now_datetime():
		frappe.throw(frappe._("El enlace ha expirado."), frappe.ValidationError)

	max_logins = frappe.utils.cint(cal.max_logins)
	if max_logins and frappe.utils.cint(cal.used_count or 0) >= max_logins:
		frappe.throw(frappe._("Se ha superado el límite de usos del enlace."), frappe.ValidationError)

	process_instance_name = cal.process_instance
	if not process_instance_name:
		frappe.throw(frappe._("El enlace no tiene asignación asociada."), frappe.ValidationError)

	pi = frappe.get_doc("Process Instance", process_instance_name)
	client_info = _build_client_info(pi.client)
	if not client_info:
		frappe.throw(frappe._("El proceso no tiene cliente asignado."), frappe.ValidationError)

	requirements = get_unified_requirements(process_instance_name)

	# Registrar uso
	frappe.db.set_value(
		"Client Access Link",
		cal_name,
		{
			"used_count": frappe.utils.cint(cal.used_count or 0) + 1,
			"last_used_at": now_datetime(),
		},
	)
	frappe.db.commit()

	return {
		"assignment_name": pi.title or pi.name,
		"client": client_info,
		"requirements": requirements,
	}
