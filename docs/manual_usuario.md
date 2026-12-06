# Manual de usuario — GESDOC SENA

Sistema de gestión y radicación de documentos. Este manual explica cómo entrar al sistema, qué puede hacer cada perfil y cómo realizar las tareas diarias.

---

## 1. Ingreso al sistema

1. Abra la dirección del sistema en el navegador (por ejemplo `http://127.0.0.1:5000`).
2. Escriba su **usuario** y su **contraseña** y pulse **Ingresar**.
3. Si la contraseña o el usuario son incorrectos, o su cuenta está inactiva, el sistema lo indica con un mensaje.

**Cierre de sesión automático:** si no usa el sistema durante **15 minutos**, la sesión se cierra por seguridad. Vuelva a ingresar.

**Cerrar sesión manualmente:** botón **Cerrar sesión** en la parte superior derecha.

**Cambio de contraseña obligatorio:** si el administrador le asignó la contraseña (cuenta nueva o restablecimiento), al ingresar el sistema le pedirá cambiarla antes de usar cualquier módulo. Escriba la contraseña actual, la nueva dos veces y pulse **Guardar contraseña**. La nueva debe tener mínimo 8 caracteres, con letras y números, y ser distinta de la anterior y del usuario.

**Cambiar contraseña en cualquier momento:** botón **Cambiar contraseña** en la parte superior derecha.

---

## 2. Perfiles y permisos

| Función | Radicador | Administrador | Auditor |
|---|:---:|:---:|:---:|
| Radicar recibidos, enviados y otros recibidos | ✔ | ✔ | — |
| Ver los documentos que radicó o tiene asignados | ✔ | ✔ | ✔ |
| Ver todos los documentos | — | ✔ | ✔ (solo consulta) |
| Gestionar, trasladar, finalizar y responder | ✔ (solo los suyos) | ✔ (todos) | — |
| Mis radicados | ✔ | ✔ | — |
| Catálogos (ciudades, dependencias, tipos de documento) | — | ✔ | — |
| Usuarios (crear, editar, activar, inactivar, eliminar) | — | ✔ | — |

El **auditor** solo consulta: puede ver documentos y su trazabilidad, pero no puede modificarlos.

---

## 3. Menú principal

El menú está a la izquierda (en pantallas pequeñas, se abre con el botón ☰).

- **Inicio:** panel con los indicadores de su radicación y sus pendientes.
- **Bandeja:** documentos recibidos que tiene asignados y están pendientes de gestión.
- **Documentos:** listado general de todos los documentos a los que tiene acceso, con búsqueda y filtros.
- **Mis radicados:** documentos que usted radicó (radicador y administrador).
- **Radicar:** submenú para crear un documento nuevo:
  - **Recibido (RE):** documento que llega a la entidad.
  - **Enviado (EN):** documento que la entidad envía a otra entidad o persona.
  - **Otro recibido (OR):** otros documentos recibidos que se asignan a un funcionario.
- **Administración** (solo administrador): **Catálogos** y **Usuarios**.

En la parte superior derecha aparecen su nombre, su perfil y el botón **Cerrar sesión**.

---

## 4. Inicio (panel)

Muestra:

- **Tarjetas:** pendientes en bandeja, recibidos activos, enviados y otros recibidos activos. Al pulsar una tarjeta, se abre el listado correspondiente.
- **Gráfica mensual:** cantidad de documentos por mes del año en curso, por tipo.
- **Gráfica de gestión:** cómo están gestionados los documentos de su bandeja.
- **Prioridad:** cuántos documentos activos son de prioridad alta, media o baja.
- **Actividad reciente:** últimas gestiones realizadas.

Los administradores y auditores también ven cuántos usuarios activos hay por perfil.

---

## 5. Radicar un documento

Desde el menú **Radicar** elija el tipo de documento. Todos los campos marcados con **\*** son obligatorios.

### 5.1 Recibido (RE)

Campos: entidad o persona, asunto, radicado de origen, contenido, fecha del documento, anexos, tipo de documento, ciudad, dependencia, funcionario asignado, prioridad, correo del funcionario y archivo PDF. **Observaciones** es opcional.

- El funcionario asignado recibe el documento en su **Bandeja** y, si hay correo configurado, una notificación por correo.

### 5.2 Enviado (EN)

Campos: dependencia, asunto, anexos, destinatario, ciudad, tipo de documento y archivo PDF. **Observaciones** es opcional.

**Responder a un recibido:** en el campo **Recibido que responde (radicado)** empiece a escribir el número de radicado, la entidad o el asunto. Aparecerán los recibidos de su bandeja que coinciden; haga clic en el correcto. Al guardar:

- El enviado queda registrado como respuesta.
- El recibido se **archiva** y sale de su bandeja.
- Ambos documentos quedan enlazados en su trazabilidad.

Este campo es opcional: si no responde a un recibido, déjelo vacío.

### 5.3 Otro recibido (OR)

Campos: remitente, funcionario destino, radicado de origen, tipo de documento, prioridad, ciudad, anexos, dependencia, archivo PDF y correo del funcionario.

### 5.4 Archivo PDF

- Solo se aceptan archivos **PDF**, de máximo **20 MB**.
- Si el archivo no es un PDF válido, el documento no se guarda.

### 5.5 Número de radicado

Al guardar, el sistema asigna un número con este formato:

`PREFIJO-AÑO-NÚMERO` → por ejemplo `RE-2026-0001`

| Prefijo | Tipo |
|---|---|
| RE | Recibido |
| EN | Enviado |
| OR | Otro recibido |

El consecutivo empieza en `0001` cada año, para cada tipo.

Después de guardar, aparece una ventana con el **número de radicado** y un **código QR**. El QR lleva directamente al documento.

---

## 6. Bandeja

La **Bandeja** lista los recibidos y otros recibidos asignados a usted que aún están activos. Desde ella puede abrir cada documento con **Abrir**.

Para gestionar un documento, ábralo y use los botones de la parte superior.

### 6.1 Gestionar

Botón **Gestionar**. Elija la gestión y, si quiere, escriba una observación:

- **Para revisión:** el documento requiere revisión.
- **Informativo:** solo para conocimiento.
- **Para respuesta:** requiere una respuesta.

Cada gestión queda registrada en la trazabilidad.

### 6.2 Trasladar

Botón **Trasladar**. Elija el funcionario destino y escriba el **motivo** (obligatorio). El documento pasa a la bandeja de ese funcionario y el traslado queda registrado. El traslado no envía correo.

### 6.3 Finalizar

Botón **Finalizar**. El documento sale de la bandeja y pasa a estado **Archivado**. La acción queda registrada. Puede escribir una observación.

### 6.4 Responder

Botón **Responder** (solo recibidos que aún no tienen respuesta y que usted puede gestionar). Abre el formulario de un enviado ya vinculado a ese recibido.

---

## 7. Documentos (listado general)

En **Documentos** aparecen juntos los recibidos, enviados y otros recibidos a los que tiene acceso.

- **Buscar:** escriba en el cuadro superior. La lista se actualiza mientras escribe. Busca por número de radicado, entidad o destinatario, y asunto.
- **Tipo:** filtre por Recibidos (RE), Enviados (EN) u Otros recibidos (OR).
- **Estado:** Todos, Activos o Archivados.

Se muestran hasta 500 resultados, ordenados del más reciente al más antiguo. Pulse **Ver** para abrir un documento.

---

## 8. Detalle y trazabilidad

Cada documento tiene una página con:

- **Datos del documento:** todos los campos registrados.
- **Trazabilidad:** la historia completa en orden cronológico: radicación, gestiones, traslados, finalización, y respuestas enlazadas entre recibidos y enviados.
- **Documento PDF:** el archivo se muestra dentro de la página. Use **Abrir en otra pestaña** si prefiere verlo aparte.
- **Volver:** regresa al listado general.

---

## 9. Mis radicados

Lista los documentos que usted radicó, aunque hayan sido asignados a otra persona. Sirve para seguir su trazabilidad.

---

## 10. Catálogos (solo administrador)

Los catálogos alimentan las listas de los formularios: **Ciudades**, **Dependencias** y **Tipos de documento**.

- **Agregar:** botón **+ Nuevo registro**. El nombre debe tener entre 2 y 100 caracteres y no puede repetirse.
- **Editar:** botón **Editar** en la fila del registro.
- **Eliminar:** botón **Eliminar** y confirmar en la ventana. Un registro **no se puede eliminar si algún documento lo usa**; el sistema indica cuántos documentos lo usan.

---

## 11. Usuarios (solo administrador)

- **Crear:** botón **+ Nuevo usuario**. Indique usuario, perfil, contraseña inicial y, si quiere, nombre, apellido y correo. El usuario deberá cambiar esa contraseña al primer ingreso.
- **Editar:** botón **Editar**. Puede cambiar nombre, apellido, correo y perfil. El nombre de usuario no se puede cambiar. Para restablecer la contraseña, escriba una nueva; si la deja vacía, se conserva la actual. Al restablecerla, el usuario deberá cambiarla al siguiente ingreso.
- **Activar / Inactivar:** un usuario inactivo no puede ingresar, pero sus documentos y su historial se conservan.
- **Eliminar:** solo se permite si el usuario **no tiene documentos ni movimientos**. Si los tiene, inactívelo.

**Protecciones:**
- No puede inactivar, eliminar ni quitarse a sí mismo el perfil de administrador.
- Siempre debe quedar al menos un administrador activo.

---

## 12. Reglas de validación

| Campo | Regla |
|---|---|
| Usuario | De 3 a 30 caracteres: letras, números, punto, guion o guion bajo. |
| Contraseña | Mínimo 8 caracteres, con letras y números. No puede ser igual al usuario. |
| Correo | Formato válido, por ejemplo `nombre@dominio.com`. |
| Fechas | No pueden ser posteriores a hoy. |
| Anexos | Número entero entre 0 y 9999. |
| Observaciones | Máximo 500 caracteres. |
| Radicado (para responder) | Formato `RE-AAAA-NNNN`, `EN-AAAA-NNNN` u `OR-AAAA-NNNN`. |
| Archivo | Solo PDF válido, máximo 20 MB. |

Si un campo no cumple, el sistema lo marca en rojo con el motivo. Revise los campos marcados y vuelva a guardar.

---

## 13. Notificaciones por correo

Cuando se radica un recibido u otro recibido, el correo del funcionario asignado recibe una notificación. Si el correo del sistema no está configurado, el documento se guarda igual y la notificación no se envía. Avise al administrador técnico en ese caso.

---

## 14. Preguntas frecuentes

**No puedo ingresar.**
Verifique usuario y contraseña (distinguen mayúsculas y minúsculas). Si el mensaje indica cuenta inactiva, pida al administrador que la active.

**No veo el botón Radicar o Mis radicados.**
El perfil auditor solo consulta. Si necesita radicar, pida al administrador que cambie su perfil.

**No encuentro un documento.**
Use la búsqueda en **Documentos** y revise los filtros de tipo y estado. Recuerde que solo ve los documentos que radicó o tiene asignados (salvo que sea administrador o auditor).

**Al responder no aparece el recibido.**
Solo aparecen los recibidos **activos** de su bandeja. Si ya fue respondido o finalizado, no aparecerá.

**Quiero corregir un documento ya radicado.**
Los documentos radicados no se editan desde la interfaz. Comuníquese con el administrador.

**Me sale "No se puede eliminar" en un catálogo o usuario.**
Tiene documentos asociados. Para catálogos, retire el valor de los documentos o use otro registro; para usuarios, inactívelo.

**La sesión se cerró sola.**
Es el cierre automático por inactividad de 15 minutos. Vuelva a ingresar.

---

## Anexo — Instalación (para el administrador técnico)

Requisitos: Python 3.13 y Git.

```powershell
git clone https://github.com/FALB0512/GESDOC_SENA_2023.git
cd GESDOC_SENA_2023\flask_app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
flask --app run init-db
flask --app run crear-admin
flask --app run run
```

Variables de entorno opcionales:

| Variable | Uso |
|---|---|
| `GESDOC_SECRET_KEY` | Clave secreta de la aplicación. **Obligatoria en producción.** |
| `GESDOC_DB` | Ruta de la base de datos. |
| `GESDOC_UPLOADS` | Carpeta donde se guardan los PDF. |
| `GESDOC_SMTP_HOST`, `GESDOC_SMTP_PORT`, `GESDOC_SMTP_USUARIO`, `GESDOC_SMTP_CLAVE`, `GESDOC_SMTP_REMITENTE` | Configuración del correo de notificaciones. |
