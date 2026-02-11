# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

"""
Endpoints para Client Access Link.

La SPA envía el token en el header X-Client-Access-Token y obtiene datos de onboarding
sin login. Solo controladores whitelisted.
"""

from __future__ import annotations

import frappe

from luve_checklist_system.luve_checklist_system.constants import (
	CLIENT_ACCESS_TOKEN_HEADER,
)
from luve_checklist_system.luve_checklist_system.read_models import (
	OnboardingDataResult,
)
from luve_checklist_system.luve_checklist_system.services.client_access_token_service import (
	ClientAccessTokenService,
)


def _token_from_header() -> str:
	"""Lee el token del header X-Client-Access-Token."""
	return (frappe.get_request_header(CLIENT_ACCESS_TOKEN_HEADER) or "").strip()


# Placeholders de marca para onboarding (por ahora hardcodeados).
_ONBOARDING_COMPANY_NAME = "Luve"
_ONBOARDING_LOGO_URL = (
	"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSqP43MIZ-MaFXmyHgfvkke91kmXYTPANma5g&s"
)
_ONBOARDING_BANNER_URL = (
	"https://img.freepik.com/free-photo/contemporary-building-exterior-skyscraper-design-concept_53876-65455.jpg"
)


@frappe.whitelist(allow_guest=True)
def get_onboarding_data() -> OnboardingDataResult:
	"""
	Devuelve datos de onboarding: nombre del cliente censurado, nombre de la empresa,
	logo y banner. Token en header X-Client-Access-Token; solo responde si es válido.
	"""
	token = _token_from_header()
	if not token:
		frappe.throw(frappe._("Token requerido."), frappe.ValidationError)
	client_name = ClientAccessTokenService.get_censored_client_name(token)
	return {
		"client_name": client_name,
		"company_name": _ONBOARDING_COMPANY_NAME,
		"logo": _ONBOARDING_LOGO_URL,
		"banner_img": _ONBOARDING_BANNER_URL,
	}
