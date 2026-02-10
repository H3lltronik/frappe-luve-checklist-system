# Copyright (c) 2026, h3lltronik and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase


EXTRA_TEST_RECORD_DEPENDENCIES: list[str] = []
IGNORE_TEST_RECORD_DEPENDENCIES: list[str] = []


class IntegrationTestProcessInstance(IntegrationTestCase):
	"""
	Integration tests for ProcessInstance.
	Use this class for testing interactions between multiple components.
	"""

	def test_sync_requirements_from_template_on_insert(self) -> None:
		"""When a new Process Instance is saved with a template, requirements are copied from template."""
		client = self._make_checklist_client()
		template = self._make_process_template_with_requirements()
		instance = frappe.new_doc("Process Instance")
		instance.title = "_Test PI Sync Insert"
		instance.process_template = template.name
		instance.client = client.name
		instance.insert()

		try:
			instance.reload()
			self._assert_requirements_copied_from_template(template, instance)
		finally:
			instance.delete()
			template.delete()
			client.delete()

	def test_sync_requirements_from_template_on_template_change(self) -> None:
		"""When process_template is changed on an existing instance, requirements are replaced from the new template."""
		client = self._make_checklist_client()
		template_a = self._make_process_template_with_requirements(
			title_prefix="Req A",
			requirement_titles=["A1", "A2"],
		)
		template_b = self._make_process_template_with_requirements(
			title_prefix="Req B",
			requirement_titles=["B1", "B2", "B3"],
		)

		instance = frappe.new_doc("Process Instance")
		instance.title = "_Test PI Sync Change"
		instance.process_template = template_a.name
		instance.client = client.name
		instance.insert()

		try:
			instance.reload()
			self.assertEqual(len(instance.requirements), 2, "Should have 2 requirements from template A")
			self.assertEqual(instance.requirements[0].title, "A1")
			self.assertEqual(instance.requirements[1].title, "A2")

			instance.process_template = template_b.name
			instance.save()
			instance.reload()
			self._assert_requirements_copied_from_template(template_b, instance)
			self.assertEqual(len(instance.requirements), 3)
			self.assertEqual(instance.requirements[0].title, "B1")
			self.assertEqual(instance.requirements[1].title, "B2")
			self.assertEqual(instance.requirements[2].title, "B3")
		finally:
			instance.delete()
			template_b.delete()
			template_a.delete()
			client.delete()

	def _make_checklist_client(self) -> frappe.Document:
		client = frappe.new_doc("Checklist Client")
		client.client_name = "_Test Client Sync"
		client.email = "test-sync@example.com"
		client.insert()
		return client

	def _make_process_template_with_requirements(
		self,
		*,
		title_prefix: str = "Req",
		requirement_titles: list[str] | None = None,
	) -> frappe.Document:
		if requirement_titles is None:
			requirement_titles = ["ID Document", "Proof of Address", "Photo"]
		template = frappe.new_doc("Process Template")
		template.process_name = f"_Test Template Sync {title_prefix}"
		for i, title in enumerate(requirement_titles, start=1):
			template.append(
				"requirements",
				{
					"idx": i,
					"title": title,
					"description": f"Bring {title}",
					"required": 1,
					"default_expiry_days": 30,
					"default_max_files": 2,
					"default_max_file_size_mb": 5.0,
				},
			)
		template.insert()
		return template

	def _assert_requirements_copied_from_template(
		self,
		template: frappe.Document,
		instance: frappe.Document,
	) -> None:
		self.assertEqual(
			len(instance.requirements),
			len(template.requirements),
			"Process Instance must have same number of requirements as template",
		)
		template_req_by_idx = {r.idx: r for r in template.requirements}
		for inst_req in instance.requirements:
			self.assertIsNotNone(inst_req.title, "title must be set")
			self.assertEqual(inst_req.workflow_state, "Pending", "new requirements start as Pending")
			self.assertEqual(
				inst_req.template_requirement,
				template_req_by_idx[inst_req.idx].name,
				f"template_requirement must point to template row (idx={inst_req.idx})",
			)
			tr = template_req_by_idx[inst_req.idx]
			self.assertEqual(inst_req.title, tr.title)
			self.assertEqual(inst_req.required, tr.required)
			self.assertEqual(inst_req.document_type, tr.document_type)
			self.assertEqual(inst_req.description, tr.description)
			self.assertEqual(inst_req.max_files, tr.default_max_files)
			self.assertEqual(inst_req.max_file_size_mb, tr.default_max_file_size_mb)
