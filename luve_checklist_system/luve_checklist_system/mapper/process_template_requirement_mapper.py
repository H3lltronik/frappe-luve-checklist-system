# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

from __future__ import annotations

from typing import Any, TypedDict

import frappe
from frappe.utils import add_days, getdate, nowdate


class TemplateRequirementRow(TypedDict, total=False):
	"""Fields we read from Process Template Requirement (child of Process Template)."""

	name: str
	idx: int
	title: str
	document_type: str | None
	description: str | None
	required: bool
	conditional_expression: str | None
	default_expiry_days: int | None
	visibility_group: str | None
	default_max_files: int | None
	default_max_file_size_mb: float | None
	default_allowed_mimetypes: str | None
	example_file_requirements: str | None


class ProcessRequirementRow(TypedDict, total=False):
	"""Fields we write to Process Requirement (child of Process Instance)."""

	idx: int
	title: str
	description: str | None
	document_type: str | None
	required: bool
	workflow_state: str | None
	valid_until: str | None
	max_files: int | None
	max_file_size_mb: float | None
	allowed_mimetypes: str | None
	custom_validation_json: str | None
	internal_notes: str | None
	template_requirement: str


class SyncContext(TypedDict, total=False):
	"""Context for mapping (e.g. from Process Instance)."""

	reception_due_date: str | None
	default_workflow_state: str


def map_template_requirement_to_process_requirement(
	template_row: TemplateRequirementRow,
	context: SyncContext,
) -> ProcessRequirementRow:
	"""
	Map a single Process Template Requirement row to a Process Requirement row.
	Does not set parent; Frappe sets it when saving the Process Instance.
	"""
	reception_due_date = context.get("reception_due_date")
	default_workflow_state = context.get("default_workflow_state") or "Pending"

	# valid_until: from default_expiry_days; base date = reception_due_date or today
	valid_until: str | None = None
	expiry_days = template_row.get("default_expiry_days")
	if expiry_days is not None and expiry_days > 0:
		base_date = getdate(reception_due_date) if reception_due_date else getdate(nowdate())
		valid_until = str(add_days(base_date, expiry_days))

	return ProcessRequirementRow(
		idx=int(template_row.get("idx") or 0),
		title=str(template_row.get("title") or "").strip() or "Requirement",
		description=template_row.get("description") or None,
		document_type=template_row.get("document_type") or None,
		required=bool(template_row.get("required", True)),
		workflow_state=default_workflow_state,
		valid_until=valid_until,
		max_files=template_row.get("default_max_files"),
		max_file_size_mb=template_row.get("default_max_file_size_mb"),
		allowed_mimetypes=template_row.get("default_allowed_mimetypes") or None,
		custom_validation_json=None,
		internal_notes=None,
		template_requirement=str(template_row.get("name") or ""),
	)


def get_process_requirements_from_template(
	template_name: str,
	context: SyncContext,
) -> list[dict[str, Any]]:
	"""
	Load all Process Template Requirement rows for the given template,
	ordered by idx, and return a list of dicts suitable for Process Instance's
	requirements table (each dict is a Process Requirement row).
	"""
	if not template_name:
		return []

	template_requirements = frappe.get_all(
		"Process Template Requirement",
		filters={"parent": template_name},
		fields=[
			"name",
			"idx",
			"title",
			"document_type",
			"description",
			"required",
			"conditional_expression",
			"default_expiry_days",
			"visibility_group",
			"default_max_files",
			"default_max_file_size_mb",
			"default_allowed_mimetypes",
			"example_file_requirements",
		],
		order_by="idx asc",
	)

	return [
		dict(map_template_requirement_to_process_requirement(row, context))
		for row in template_requirements
	]
