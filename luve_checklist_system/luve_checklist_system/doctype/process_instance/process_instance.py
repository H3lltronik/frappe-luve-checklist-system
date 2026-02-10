# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

from __future__ import annotations

import secrets
from typing import Any

import frappe
from frappe.model.document import Document

from luve_checklist_system.luve_checklist_system.mapper import (
	SyncContext,
	get_process_requirements_from_template,
)


class ProcessInstance(Document):
	def validate(self) -> None:
		self._sync_requirements_from_template_if_needed()

	def _sync_requirements_from_template_if_needed(self) -> None:
		if not self.process_template:
			return
		# Sync when new or when template was changed
		if self.is_new():
			self._sync_requirements_from_template()
			return
		previous_template = self.get_db_value("process_template")
		if previous_template != self.process_template:
			self._sync_requirements_from_template()

	def _sync_requirements_from_template(self) -> None:
		context: SyncContext = {
			"reception_due_date": self.reception_due_date,
			"default_workflow_state": "Pending",
		}
		rows = get_process_requirements_from_template(self.process_template, context)
		self.requirements = []
		for row in rows:
			self.append("requirements", row)


@frappe.whitelist()
def send_access_link_to_client(
	process_instance: str | None = None,
	process_instances: list[str] | str | None = None,
) -> dict[str, Any]:
	"""
	Crea Client Access Link y envía el correo al cliente en la misma petición (o falla).
	FUTURO: encolar la tarea con frappe.enqueue(run_create_access_link_and_send_email, ...)
	en lugar de ejecutar aquí, para no bloquear la petición y tener reintentos en worker.
	"""
	if process_instances is not None:
		if isinstance(process_instances, str):
			process_instances = frappe.parse_json(process_instances) or [process_instances]
		names = list(process_instances) if isinstance(process_instances, list) else [process_instances]
	elif process_instance:
		names = [process_instance]
	else:
		frappe.throw(frappe._("Indica al menos un Process Instance (process_instance o process_instances)."))

	# Ejecución síncrona en este request (en el futuro: encolar con run_create_access_link_and_send_email)
	results: list[dict[str, Any]] = []
	for name in names:
		out = _create_access_link_and_send_email(name)
		results.append(out)
		if not out.get("success") and len(results) == 1:
			frappe.throw(out.get("message", frappe._("Error al enviar link.")))

	if len(results) == 1:
		return results[0]
	return {
		"success": all(r.get("success") for r in results),
		"message": frappe._("Enviados {0} de {1} links.").format(
			sum(1 for r in results if r.get("success")), len(results)
		),
		"results": results,
	}


def _create_access_link_and_send_email(process_instance_name: str) -> dict[str, Any]:
	pi = frappe.get_doc("Process Instance", process_instance_name)
	pi.check_permission("read")

	client_name = pi.client
	if not client_name:
		return {"success": False, "message": frappe._("El proceso no tiene cliente asignado.")}

	email = frappe.db.get_value("Checklist Client", client_name, "email")
	if not email or not email.strip():
		return {"success": False, "message": frappe._("El cliente no tiene email configurado.")}

	token = secrets.token_urlsafe(32)

	cal = frappe.get_doc(
		{
			"doctype": "Client Access Link",
			"process_instance": pi.name,
			"token": token,
			"created_by": frappe.session.user,
			"is_active": 1,
			"max_logins": frappe.utils.cint(pi.get("max_login_attempts_access_link")) or 0,
		}
	)
	cal.insert(ignore_permissions=False)

	base_url = frappe.utils.get_url()
	# Ruta preparada para cuando exista la página/endpoint de acceso con token
	access_url = f"{base_url}/app/access-cliente?token={token}"

	subject = frappe._("Link de acceso a tu proceso: {0}").format(pi.title or pi.name)
	content = f"""
		<p>{frappe._("Hola,")}</p>
		<p>{frappe._("Te enviamos el enlace para acceder a tu proceso:")} <strong>{frappe.utils.escape_html(pi.title or pi.name)}</strong>.</p>
		<p><a href="{access_url}">{frappe._("Acceder al proceso")}</a></p>
		<p>{frappe._("Si el enlace no funciona, copia y pega esta URL en tu navegador:")}<br>{access_url}</p>
		<p>{frappe._("Saludos.")}</p>
	"""
	frappe.sendmail(
		recipients=[email.strip()],
		subject=subject,
		content=content,
	)

	return {
		"success": True,
		"message": frappe._("Link enviado a {0}").format(email),
		"access_link_name": cal.name,
	}


def run_create_access_link_and_send_email(process_instance_name: str) -> dict[str, Any]:
	"""
	Ejecutado por el worker: operación atómica (crear token, registrar Client Access Link,
	enviar correo). No está whitelisted; se invoca vía frappe.enqueue.
	Si falla, lanza para que el job quede marcado como fallido y se pueda reintentar.
	"""
	out = _create_access_link_and_send_email(process_instance_name)
	if not out.get("success"):
		frappe.throw(out.get("message", frappe._("Error al crear enlace y enviar correo.")))
	return out
