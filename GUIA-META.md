# Guía de Meta: conectar tu Instagram (paso a paso)

Al terminar tendrás las dos cosas que necesita el proyecto:

- **`IG_TOKEN`**: la llave para publicar y leer métricas en tu Instagram. **No caduca nunca.**
- **`IG_USER_ID`**: el número de tu cuenta de Instagram.

Tiempo: unos 20 minutos. Comprobado en la web real de Meta el 26-nov-2026. Meta cambia sus pantallas a menudo: si algo no coincide, busca el botón con un nombre parecido.

> **Con Claude Code:** abre esta carpeta con Claude Code y dile *"guíame con la GUIA-META.md usando Playwright"*.
> Claude abre el navegador y va pulsando por ti. **Tú escribes siempre las contraseñas y los códigos**: Claude no debe verlos.

## Antes de empezar

- [ ] Una **cuenta de Instagram profesional** (de empresa o de creador) que ya tenga la opción de **Trial Reels** en la app.
- [ ] Una **cuenta de Facebook** con la que entrar en [developers.facebook.com](https://developers.facebook.com/). La primera vez, Meta te pide registrarte como desarrollador (es gratis).
- [ ] Un **porfolio empresarial** de Meta (antes "Business Manager"). Si no tienes, lo creas en el paso 4: **es obligatorio**.
- [ ] La **verificación en dos pasos** activada en Facebook: el porfolio la puede pedir.

## 1. Crear la app

1. Entra en [developers.facebook.com/apps](https://developers.facebook.com/apps/) → **Crear aplicación**.
2. **Detalles de la aplicación**: escribe un nombre (por ejemplo `Trial Reels`) → **Siguiente**.
3. **Casos de uso**: en *Filtrar por*, elige **Administración de contenido** → marca **Administrar mensajes y contenido en Instagram** → **Siguiente**.
4. **Empresa**: elige **Aún no quiero conectar un porfolio empresarial** → **Siguiente** (lo conectas en el paso 4).
5. **Requisitos**: dirá *"No se han identificado requisitos"* → **Siguiente**.
6. **Información general** → **Crear aplicación**. Meta te pide **tu contraseña de Facebook**: escríbela tú.

La app queda **"Sin publicar"** (modo desarrollo). Así se queda: **no hace falta publicarla ni pasar la revisión de Meta**, porque solo la usas con tu propia cuenta.

## 2. Añadir el permiso de las métricas

Sin este permiso el proyecto publica, pero no sabe cuántas visitas tiene cada vídeo.

1. Menú de la izquierda → **Casos de uso** → **Personalizar** en *Administrar mensajes y contenido en Instagram*.
2. Pestaña **Permisos y funciones**.
3. Busca **`instagram_manage_insights`** → **Añadir**. Debe quedar en *"Listo para prueba"*.

## 3. Dar permiso a tu cuenta de Instagram (tester)

1. Menú de la izquierda → **Roles de la aplicación** → **Roles** → **Añadir personas**.
2. Elige **Evaluador de Instagram** → escribe tu usuario de Instagram (sin @) → selecciónalo → **Añadir**. Saldrá como **Pendiente**.
3. Acepta la invitación **desde tu Instagram**: abre [instagram.com/accounts/manage_access](https://www.instagram.com/accounts/manage_access/) → pestaña **Invitaciones de tester** → **Aceptar**.
4. Vuelve a Meta y recarga: ya no pone *Pendiente*.

## 4. Conectar el porfolio y crear el "ajuste"

1. **Casos de uso** → **Personalizar** → pestaña **API setup with Unified login**.
2. Saldrá el aviso *"Es obligatorio seleccionar un porfolio empresarial"* → **+ Portfolio comercial** → elige el tuyo (o **Create a new business portfolio**) → **Connect**.
   - Si pide **autenticación en dos pasos**, se abre otra pestaña: complétala y pulsa **Reintentar**.
3. En **1. Configura tu aplicación** → **Crear nueva configuración** → **Crear desde una plantilla**.
4. **Importante:** la plantilla **no lleva** `instagram_manage_insights`. Para añadirlo:
   1. Menú de la izquierda → **Inicio de sesión con Facebook para empresas** → **Ajustes**.
   2. En tu ajuste → **Editar**.
   3. **Nombre**: si dice que es demasiado largo (máximo 30 letras), pon `Trial Reels` → **Siguiente**.
   4. **Variación**: General → **Siguiente**.
   5. **Identificador**: comprueba que está en **Identificador de acceso de usuario del sistema** y caducidad **Nunca** → **Siguiente**.
   6. **Activos** → **Siguiente**.
   7. **Permisos**: abre la lista y marca **`instagram_manage_insights`**. Tienen que quedar **7 opciones seleccionadas** → **Guardar**.

## 5. Generar el token

1. Vuelve a **Casos de uso** → **Personalizar** → **API setup with Unified login**.
2. Abre **2. Genera identificadores de acceso**. Ahí sale tu cuenta de Instagram con su **identificador** (un número largo): **ese número es tu `IG_USER_ID`**, apúntalo.
3. Pulsa **Generar identificador**. Se abre una ventana de inicio de sesión: **entra con Instagram** (con Facebook puede fallar) y acepta los permisos.
4. Sale *"Identificador generado"*. **Solo se enseña una vez.** Marca **Acepto** → **Copiar**.
5. Pégalo en tu archivo `.env` como `IG_TOKEN=...`. Nunca lo pegues en un chat, en un correo ni en GitHub (salvo en *Secrets*, ver INSTALAR.md).

## 6. Comprobar que funciona

En la carpeta del proyecto:

```bash
python -X utf8 motor/comprobar.py
```

Tiene que decir tu usuario de Instagram y, en permisos, **`instagram_manage_insights`** y **`instagram_content_publish`**.

## Si algo falla

| Mensaje | Qué pasa | Qué hacer |
|---|---|---|
| `(#10) Application does not have permission for this action` al leer métricas | El token se generó sin `instagram_manage_insights` | Haz el paso 4.4 y vuelve a generar el token (paso 5) |
| *"Es obligatorio seleccionar un porfolio empresarial"* | Falta el porfolio | Paso 4.2 |
| Tu cuenta no aparece en *Genera identificadores de acceso* | No aceptaste la invitación de tester | Paso 3.3 |
| *"Autenticación en dos pasos obligatoria"* | Tu porfolio la exige | Actívala en Facebook y pulsa **Reintentar** |
| El token dejó de funcionar | Lo borraste o quitaste el permiso en Instagram | Repite el paso 5 |
