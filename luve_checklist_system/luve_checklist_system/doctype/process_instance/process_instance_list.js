// Copyright (c) 2026, h3lltronik and contributors
// For license information, please see license.txt

frappe.listview_settings["Process Instance"] = {
	onload: function (listview) {
		listview.page.add_action_item(__("Enviar link de acceso al cliente"), function () {
			const selected = listview.get_checked_items();
			if (!selected.length) {
				frappe.msgprint(__("Selecciona al menos un proceso."));
				return;
			}
			const names = selected.map((d) => d.name);
			frappe.call({
				method:
					"luve_checklist_system.luve_checklist_system.doctype.process_instance.process_instance.send_access_link_to_client",
				args: { process_instances: names },
				freeze: true,
				callback: function (r) {
					if (r.exc) return;
					if (r.message && r.message.success) {
						frappe.show_alert({ message: __("Link enviado"), indicator: "green" });
						listview.refresh();
					}
					if (r.message && r.message.message) {
						frappe.msgprint(r.message.message);
					}
				},
			});
		});
	},
};
