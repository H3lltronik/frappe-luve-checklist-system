# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

"""
Controlador para solicitar URLs pre-firmadas de subida (S3).
Lee el token del header X-Client-Access-Token, valida y delega en el servicio
la generación de pre-signed URLs y la creación atómica de Upload Tokens.
"""

from __future__ import annotations

import frappe

from luve_checklist_system.luve_checklist_system.constants import (
	CLIENT_ACCESS_TOKEN_HEADER,
)
from luve_checklist_system.luve_checklist_system.read_models import (
	FileUploadRequestItem,
)
from luve_checklist_system.luve_checklist_system.services.client_access_token_service import (
	ClientAccessTokenService,
)
from luve_checklist_system.luve_checklist_system.services.client_file_requirements_service import (
	ClientFileRequirementsService,
)
from luve_checklist_system.luve_checklist_system.services.s3_service import S3ConnectionParams


def get_s3_connection_params() -> S3ConnectionParams:
	"""
	Lee parámetros de conexión S3 desde site config (site_config.json).
	Claves: s3_access_key, s3_secret_key, s3_bucket, s3_region; opcional: s3_endpoint_url.
	"""
	conf = frappe.conf
	params = S3ConnectionParams(
		access_key=conf.get("s3_access_key") or "",
		secret_key=conf.get("s3_secret_key") or "",
		bucket=conf.get("s3_bucket") or "",
		region=conf.get("s3_region") or "",
		endpoint_url=conf.get("s3_endpoint_url"),
	)
	if not all(params.get(k) for k in ("access_key", "secret_key", "bucket", "region")):
		frappe.throw(
			frappe._(
				"Configuración S3 incompleta. Defina s3_access_key, s3_secret_key, s3_bucket y s3_region en site config."
			),
			frappe.ValidationError,
		)
	return params


@frappe.whitelist(allow_guest=True)
def request_upload_urls() -> dict:
	"""
	POST: body es un array JSON de FileUploadRequestItem (name, mime_type, size,
	requirement_id, requirement_type), o un objeto {"files": [...]}.
	Frappe pone un array crudo en form_dict["data"]; si envías {"files": [...]} queda en form_dict["files"].
	Token en header X-Client-Access-Token.

	:return: Dict con results y upload_token_ids.
	"""
	token = (frappe.get_request_header(CLIENT_ACCESS_TOKEN_HEADER) or "").strip()
	cal = ClientAccessTokenService.validate_token(token)

	raw = frappe.form_dict.get("data") or frappe.form_dict.get("files") or []
	if isinstance(raw, str):
		raw = frappe.parse_json(raw)
	files_list: list[FileUploadRequestItem] = raw if isinstance(raw, list) else []
	bucket_params = get_s3_connection_params()

	service = ClientFileRequirementsService(
		access_key=bucket_params["access_key"],
		secret_key=bucket_params["secret_key"],
		bucket=bucket_params["bucket"],
		region=bucket_params["region"],
		endpoint_url=bucket_params.get("endpoint_url"),
	)
	results = service.attend_process_instance(
		file_metadata_list=files_list,
		bucket_params=bucket_params,
		client_access_link_name=cal.name,
	)

	return {
		"results": [
			{
				"key": r["key"],
				"url": r["url"],
				"content_type": r["content_type"],
				"requirement_type": r["requirement_type"],
				"process_requirement": r.get("process_requirement"),
				"extra_requirement": r.get("extra_requirement"),
				"upload_token_id": r["upload_token_id"],
			}
			for r in results
		],
		"upload_token_ids": [r["upload_token_id"] for r in results],
	}
