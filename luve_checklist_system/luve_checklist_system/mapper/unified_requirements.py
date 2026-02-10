# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

"""
Unified view of Process Instance requirements: ordinary (Process Requirement)
and extra (Extra Requirement) in a single list, same shape, for consumers (e.g. API).
"""

from __future__ import annotations

from typing import Any, TypedDict

import frappe


class UnifiedRequirement(TypedDict, total=False):
	"""Single requirement in unified form; requirement_type and requirement_id identify source."""

	requirement_type: str  # "ordinary" | "extra"
	requirement_id: str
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
	due_date: str | None  # only for extra


def _row_to_unified(
	row: dict[str, Any],
	requirement_type: str,
	requirement_id: str,
) -> UnifiedRequirement:
	out: UnifiedRequirement = {
		"requirement_type": requirement_type,
		"requirement_id": requirement_id,
		"idx": int(row.get("idx") or 0),
		"title": (row.get("title") or "").strip(),
		"description": row.get("description") or None,
		"document_type": row.get("document_type") or None,
		"required": bool(row.get("required")),
		"workflow_state": row.get("workflow_state") or None,
		"valid_until": str(row["valid_until"]) if row.get("valid_until") else None,
		"max_files": row.get("max_files"),
		"max_file_size_mb": row.get("max_file_size_mb"),
		"allowed_mimetypes": row.get("allowed_mimetypes") or None,
		"due_date": None,
	}
	if requirement_type == "extra" and row.get("due_date"):
		out["due_date"] = str(row["due_date"])
	return out


def get_unified_requirements(process_instance_name: str) -> list[UnifiedRequirement]:
	"""
	Load Process Instance and return requirements + extra_requirements as a single
	list in unified shape, sorted by idx, requirement_type, requirement_id.
	"""
	pi = frappe.get_doc("Process Instance", process_instance_name)
	result: list[UnifiedRequirement] = []

	for row in pi.requirements or []:
		result.append(
			_row_to_unified(
				row.as_dict(),
				"ordinary",
				row.name or "",
			)
		)
	for row in pi.extra_requirements or []:
		result.append(
			_row_to_unified(
				row.as_dict(),
				"extra",
				row.name or "",
			)
		)

	result.sort(key=lambda r: (r["idx"], r["requirement_type"], r["requirement_id"]))
	return result
