// Copyright (c) 2026, h3lltronik and contributors
// For license information, please see license.txt

frappe.ui.form.on("Process Instance", {
	refresh: function (frm) {
		if (frm.is_new()) return;
		frm.add_custom_button(__("Enviar link al cliente"), function () {
			frappe.call({
				method:
					"luve_checklist_system.luve_checklist_system.doctype.process_instance.process_instance.send_access_link_to_client",
				args: { process_instance: frm.doc.name },
				freeze: true,
				callback: function (r) {
					if (r.message && r.message.success) {
						frappe.show_alert({ message: __("Link enviado"), indicator: "green" });
					}
					if (r.message && r.message.message) {
						frappe.msgprint(r.message.message);
					}
				},
			});
		}, __("Acciones"));
	},
});
