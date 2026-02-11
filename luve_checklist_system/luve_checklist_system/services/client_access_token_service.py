# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

"""
Servicio de validación de tokens de Client Access Link.
Comprueba que el token exista, no haya expirado y no haya superado el límite de usos.
Permite obtener el nombre del cliente censurado cuando el token es válido.
"""

from __future__ import annotations

import frappe
from frappe.model.document import Document
from frappe.utils import get_datetime, now_datetime

from luve_checklist_system.luve_checklist_system.utils.client_name_utils import (
	censor_client_name,
)


class ClientAccessTokenService:
	"""
	Responsable de validar tokens de cliente contra el doctype Client Access Link.
	Revisa que el access token no haya expirado ni superado su límite de usos.
	"""

	@staticmethod
	def get_censored_client_name(token: str) -> str:
		"""
		Valida el token y devuelve el nombre del cliente censurado (primeras 2 letras
		por palabra + ****). Solo si el token es válido.
		:param token: Token del Client Access Link.
		:return: Nombre censurado, ej. "Ca**** Go****".
		"""
		cal = ClientAccessTokenService.validate_token(token)
		process_instance_name = cal.process_instance
		if not process_instance_name:
			frappe.throw(
				frappe._("El enlace no tiene asignación asociada."),
				frappe.ValidationError,
			)
		client_name = frappe.db.get_value(
			"Process Instance",
			process_instance_name,
			"client",
		)
		if not client_name:
			frappe.throw(
				frappe._("El proceso no tiene cliente asignado."),
				frappe.ValidationError,
			)
		full_name = frappe.db.get_value(
			"Checklist Client",
			client_name,
			"client_name",
		)
		if not full_name:
			return ""
		return censor_client_name(str(full_name))

	@staticmethod
	def validate_token(token: str) -> Document:
		"""
		Valida el token y devuelve el documento Client Access Link si es válido.
		Lanza frappe.ValidationError si el token no existe, está inactivo,
		ha expirado o ha superado el límite de usos.
		"""
		if not token or not str(token).strip():
			frappe.throw(frappe._("Token requerido."), frappe.ValidationError)

		token_str = str(token).strip()
		cal_name = frappe.db.get_value(
			"Client Access Link",
			{"token": token_str, "is_active": 1},
			"name",
		)
		if not cal_name:
			frappe.throw(
				frappe._("Enlace no encontrado o inactivo."),
				frappe.ValidationError,
			)

		cal = frappe.get_doc("Client Access Link", cal_name)

		if cal.expires_at and get_datetime(cal.expires_at) < now_datetime():
			frappe.throw(
				frappe._("El enlace ha expirado."),
				frappe.ValidationError,
			)

		max_logins = frappe.utils.cint(cal.max_logins)
		used_count = frappe.utils.cint(cal.used_count or 0)
		# max_logins == 0 means unlimited usage
		if max_logins > 0 and used_count >= max_logins:
			frappe.throw(
				frappe._("Se ha superado el límite de usos del enlace."),
				frappe.ValidationError,
			)

		return cal
