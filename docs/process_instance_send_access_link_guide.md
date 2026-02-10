# Guía: “Enviar link de acceso al cliente” en Process Instance

Objetivo: desde la **lista** de Process Instance y desde el **formulario** de un proceso, tener una acción que cree un **Client Access Link**, genere un link con token y envíe un correo al cliente con ese link. El token del link será el mismo que en el DocType para hacer match después.

---

## 1. Backend: endpoint que crea Client Access Link y envía el correo

### 1.1 Dónde y cómo exponer el método

- El método debe estar **whitelisted** (`@frappe.whitelist()`) para poder llamarlo desde el cliente con `frappe.call()`.
- Ubicación recomendada: en el **controller** del DocType que dispara la acción, por ejemplo `process_instance.py`, o en un módulo de API de la app (p. ej. `luve_checklist_system/api.py` o `process_instance_api.py`). Si lo pones en el controller del DocType, la ruta será algo como `luve_checklist_system.luve_checklist_system.doctype.process_instance.process_instance.send_access_link_to_client`.

### 1.2 Firma sugerida del método

- Recibir el **name** del Process Instance (o una lista de names si quieres soportar “varios seleccionados” desde la lista).
- Devolver algo simple para el cliente: p. ej. `{"success": True, "message": "..."}` o el nombre del Client Access Link creado.

Ejemplo de firma:

```python
@frappe.whitelist()
def send_access_link_to_client(process_instance: str) -> dict:
    # process_instance: name del Process Instance (o, si quieres, lista de names)
    ...
```

Si desde la lista envías varios:

```python
@frappe.whitelist()
def send_access_link_to_client(process_instances: str | list[str]) -> dict:
    if isinstance(process_instances, str):
        process_instances = [process_instances]
    ...
```

### 1.3 Lógica interna del endpoint (resumen)

1. **Validar y cargar Process Instance**
   - Obtener el doc: `frappe.get_doc("Process Instance", process_instance)`.
   - Verificar permisos (p. ej. que el usuario pueda leer ese Process Instance).

2. **Obtener email del cliente**
   - Process Instance tiene Link `client` → Checklist Client.
   - Checklist Client tiene campo `email`.
   - Si no hay email, devolver error claro (p. ej. “El cliente no tiene email configurado”).

3. **Generar token**
   - Usar algo único y seguro, p. ej. `secrets.token_urlsafe(32)` (Python).
   - Ese token se guardará en **Client Access Link** y luego podrás usarlo para hacer match con “el doctype instance” cuando lo implementes.

4. **Crear el DocType Client Access Link**
   - Crear un documento **Client Access Link** con:
     - `process_instance` = name del Process Instance.
     - `client` = client del Process Instance (si aplica).
     - `token` = el token generado.
     - Opcional: `created_by` = `frappe.session.user`, fechas, `max_logins` (p. ej. desde `max_login_attempts_access_link` del Process Instance si lo tienes), etc.
   - Guardar: `cal.insert()` o `cal.save()`.

5. **Construir la URL del link**
   - La URL debe incluir el token para que el cliente abra la página/enpoint que validará ese token.
   - Ejemplo: `f"{frappe.utils.get_url()}/api/method/luve_checklist_system.public.access_with_token?token={token}"` o una ruta de página web tipo `/app/access-cliente?token=...`.
   - Dejar preparado para que más adelante esa URL sea la que haga “match” con el Process Instance vía token.

6. **Enviar el correo**
   - Usar `frappe.sendmail()`:
     - `recipients=[email_del_cliente]`
     - `subject="..."`  (ej. “Link de acceso a tu proceso”)
     - `content` o `message`: HTML o texto con el enlace (la URL construida arriba).
   - Documentación: en el core de Frappe, `frappe.email` (por ejemplo `frappe.sendmail(recipients=..., subject=..., content=...)`).

7. **Devolver respuesta**
   - Por ejemplo: `return {"success": True, "message": "Link enviado a ...", "access_link_name": cal.name}`.

Con esto ya tienes un **único endpoint** que crea el Client Access Link y envía el correo; tanto la acción de lista como el botón del formulario llamarán a este mismo método.

---

## 2. Lista de Process Instance: acción en el dropdown de acciones

### 2.1 Archivo

- Crear (o editar) el archivo de **list view** del DocType:
  - Ruta: `.../doctype/process_instance/process_instance_list.js`

### 2.2 Añadir la opción al dropdown

- En Frappe, las acciones del dropdown de la lista se configuran con **listview_settings** y, típicamente, **onload** + `listview.page.add_action_item(...)`.
- Ejemplo de estructura:

```javascript
frappe.listview_settings["Process Instance"] = {
	onload: function (listview) {
		listview.page.add_action_item(__("Enviar link de acceso al cliente"), function () {
			const selected = listview.get_checked_items();
			if (!selected.length) {
				frappe.msgprint(__("Selecciona al menos un proceso."));
				return;
			}
			// Si solo quieres uno: selected[0].name
			const names = selected.map((d) => d.name);
			frappe.call({
				method: "luve_checklist_system.luve_checklist_system.doctype.process_instance.process_instance.send_access_link_to_client",
				args: { process_instances: names },
				freeze: true,
				callback: function (r) {
					if (r.message && r.message.success) {
						frappe.show_alert({ message: __("Link enviado"), indicator: "green" });
						listview.refresh();
					}
				},
			});
		});
	},
};
```

- Ajusta el **method** a la ruta real de tu método (módulo + doctype + función).
- Si tu backend solo recibe un name, en vez de `process_instances` envía un solo `process_instance` y, si hay varios seleccionados, puedes mostrar un diálogo o procesar solo el primero.

Así tendrás la opción **“Enviar link de acceso al cliente”** en el dropdown de acciones de la lista de Process Instance.

---

## 3. Formulario de Process Instance: botón que hace lo mismo

### 3.1 Archivo

- Editar el JS del form del DocType:
  - Ruta: `.../doctype/process_instance/process_instance.js`

### 3.2 Añadir el botón en `refresh`

- En el evento **refresh** del form, usa `frm.add_custom_button(...)` para añadir un botón con texto corto (p. ej. “Enviar link al cliente”).
- Ese botón debe llamar al **mismo método** del backend, pasando el name del documento actual.

Ejemplo:

```javascript
frappe.ui.form.on("Process Instance", {
	refresh: function (frm) {
		if (frm.is_new()) return;
		frm.add_custom_button(__("Enviar link al cliente"), function () {
			frappe.call({
				method: "luve_checklist_system.luve_checklist_system.doctype.process_instance.process_instance.send_access_link_to_client",
				args: { process_instance: frm.doc.name },
				freeze: true,
				callback: function (r) {
					if (r.message && r.message.success) {
						frappe.show_alert({ message: __("Link enviado"), indicator: "green" });
					}
				},
			});
		}, __("Acciones"));
	},
});
```

- El tercer argumento `__("Acciones")` agrupa el botón en un dropdown; si lo cambias a `""` o otro grupo, se verá en ese menú.
- Ajusta de nuevo el **method** a la ruta real de tu `send_access_link_to_client`.

Con esto, en el detalle de un Process Instance tendrás un botón (o entrada en un menú) que hace lo mismo que la acción de la lista.

---

## 4. Resumen de flujo

| Paso | Dónde | Qué hacer |
|------|--------|-----------|
| 1 | Backend (Python) | Método `@frappe.whitelist()` que recibe process_instance (o lista), crea Client Access Link con token, construye URL con ese token, envía correo con la URL y devuelve un resultado. |
| 2 | Lista | `process_instance_list.js`: `listview_settings["Process Instance"].onload` → `add_action_item("Enviar link de acceso al cliente", ...)` que llama con los nombres seleccionados (o el primero). |
| 3 | Formulario | `process_instance.js`: en `refresh`, `add_custom_button("Enviar link al cliente", ...)` que llama al mismo método con `frm.doc.name`. |

El **token** lo generas al crear el Client Access Link y lo incluyes en la URL que envías por correo; más adelante podrás usar ese mismo token en el endpoint/página que abra el cliente para hacer el match con el Process Instance (por ejemplo leyendo el Client Access Link por token y de ahí el `process_instance`).

---

## 5. Referencias rápidas

- **Botón en form:** [Adding Custom Button To Form](https://docs.frappe.io/framework/user/en/guides/app-development/adding-custom-button-to-form) — `frm.add_custom_button(label, callback, group)` en el evento `refresh`.
- **Acciones en lista:** `frappe.listview_settings["DocType"].onload` y `listview.page.add_action_item(label, callback)`; obtener filas seleccionadas con `listview.get_checked_items()`.
- **Llamada al servidor:** `frappe.call({ method: "...", args: {...}, freeze: true, callback: ... })`; el método debe estar en un módulo Python con `@frappe.whitelist()`.
- **Envío de correo:** `frappe.sendmail(recipients=[...], subject=..., content=...)` (ver `frappe.email`).
- **Token:** por ejemplo `import secrets; token = secrets.token_urlsafe(32)` al crear el Client Access Link.

Si indicas la ruta exacta del método (módulo + nombre de la función), se puede ajustar el `method` en los ejemplos de JS a tu código real.
