# Landing de hermeskopio.com

Sitio estático (HTML/CSS plano, sin build ni dependencias) que se publica en
`https://hermeskopio.com` con GitHub Pages. Vive en esta carpeta, gitignoreada
en el repo de la app, con **repositorio y CI propios** — mismo esquema que
`.panel_admon/`.

## Estructura

```
site/                      # lo único que se publica
├── index.html             # página principal
├── privacidad/            # política de privacidad (borrador)
├── terminos/              # términos y condiciones (borrador)
├── eliminar-cuenta/       # cómo eliminar la cuenta y formulario web (A.8); confirmar/ es la página del enlace del correo
├── seguridad/             # política de reporte de vulnerabilidades (A.13.3): seguridad@hermeskopio.com, sin recompensas
├── recuperar/             # puente del link de recuperación de contraseña
├── post/, post-stg/       # destino de los enlaces "Compartir" de un post (prod / staging)
├── negocio/, negocio-stg/ # destino de los enlaces "Compartir" de un negocio (prod / staging)
├── .well-known/assetlinks.json  # Android App Links: deja que la app abra /post/, /negocio/ y sus versiones -stg
├── .well-known/security.txt     # RFC 9116: contacto de seguridad y enlace a /seguridad/. Vence el 2027-12-01: renovar el campo Expires antes
├── 404.html
├── robots.txt             # excluye /recuperar/, /post/, /negocio/ (y sus -stg) y apunta al sitemap
├── sitemap.xml            # las 5 páginas indexables — añadir aquí cualquier página nueva
└── assets/                # styles.css, recuperar.js, icono.png, logo.png, og.png (imagen al compartir)
legal/                     # fuente de los textos legales, en Markdown (ver «Textos legales»)
scripts/generar_legal.py   # genera site/privacidad/, site/terminos/ y site/autorizacion/ desde legal/
.github/workflows/deploy.yml
```

## Textos legales

`legal/` es la fuente de la política de privacidad, los términos y el texto de
la autorización que se acepta al registrarse en la app, uno por versión:
`privacidad-v1.md`, `terminos-v1.md`, `autorizacion-v1.md`. Los escribe la
tarea A.5 del plan de mitigación, en el repo de gobernanza.

- **Una versión publicada no se edita.** Un cambio es un archivo nuevo
  (`privacidad-v2.md`), y la app pide aceptar la nueva versión cuando se publica en el panel (A.7).
- **El HTML se genera, no se escribe a mano:**

  ```bash
  python3 scripts/generar_legal.py                      # escribe site/privacidad/, site/terminos/, site/autorizacion/ y sus /vN/
  python3 scripts/generar_legal.py --vista-previa /tmp/legal   # para revisar un borrador
  ```

  La versión más alta queda en `/privacidad/` y cada versión en
  `/privacidad/vN/`, que nunca cambia. El despliegue corre
  `--comprobar` y falla si `site/` no coincide con `legal/`.
- **Los espacios `[[...]]` frenan la publicación.** Mientras un texto tenga
  alguno (el NIT, la dirección y la fecha de vigencia de la SAS, los plazos
  de A.10, las condiciones del plan premium), el script no escribe en
  `site/` y la landing sigue mostrando los borradores anteriores. Se llenan
  en la tarea D.5, y ese día hay que releer cada texto contra lo que hace la
  app: describen funciones de la fase A (eliminar la cuenta, los datos del
  responsable del negocio, el aviso antes de un bloqueo) que tienen que
  existir cuando se publiquen.
- **La app enlaza los tres** desde la casilla del registro (A.7). Después de
  publicar una versión aquí, se pone vigente en el panel, en «Documentos
  legales»: desde ese momento la app pide aceptarla, sin actualizarse.

`assets/icono.png` y `assets/logo.png` son copias de `assets/icons/app_icon.png`
y `assets/images/splash_logo.png` del repo de la app.

## Ver en local

```bash
python3 -m http.server 8080 -d site
# http://localhost:8080
```

Hace falta un servidor (no abrir los `.html` con `file://`): todas las rutas
son absolutas (`/assets/...`), porque el sitio se sirve desde la raíz del
dominio.

## Desplegar en GitHub Pages

1. Crear un repositorio en GitHub y subir el contenido de esta carpeta a `main`.
2. Settings → Pages → Build and deployment → Source: **"GitHub Actions"**.
3. Settings → Pages → Custom domain: `hermeskopio.com`, y marcar
   **"Enforce HTTPS"** cuando GitHub termine de emitir el certificado.
4. En el DNS del dominio, añadir (sin tocar los registros MX/TXT de correo):
   - 4 registros `A` en `@`: `185.199.108.153`, `185.199.109.153`,
     `185.199.110.153`, `185.199.111.153`
   - 1 registro `CNAME` en `www` → `<usuario>.github.io`
5. Cada push a `main` publica `site/` tal cual.

Las IPs son las que documenta GitHub para dominios apex — confirmarlas en la
documentación de GitHub Pages al configurarlo.

## Pendientes

- **Páginas legales**: `privacidad/`, `terminos/` y `autorizacion/` son
  borradores hasta que se publique la versión 1 desde
  `legal/` (ver «Textos legales»). `eliminar-cuenta/` se reescribe en A.8.
- **Botones de descarga**: hoy dicen "Próximamente". Cuando la app esté
  publicada, convertir cada `<li class="store">` de `index.html` en un enlace
  a la tienda.
- **Google Search Console**: el sitio ya tiene los metadatos SEO, el
  `sitemap.xml` y el `robots.txt`, pero Google no lo indexará pronto si no se
  registra:
  1. En [Search Console](https://search.google.com/search-console), añadir
     `hermeskopio.com` como propiedad de tipo **"Dominio"**.
  2. Verificarla con el registro `TXT` que entrega Google, en el DNS del
     registrador. Es un registro adicional: no reemplaza los TXT de correo
     (SPF/DMARC) que ya existen.
  3. En "Sitemaps", enviar `https://hermeskopio.com/sitemap.xml`.
  4. En "Inspección de URLs", pegar `https://hermeskopio.com/` y pulsar
     "Solicitar indexación".

  La indexación suele tardar de unos días a un par de semanas. Conviene
  validar además la página principal en la "Prueba de resultados
  enriquecidos" de Google, porque los datos estructurados (JSON-LD) no se han
  pasado por ninguna herramienta de validación de Google.

## Eliminar la cuenta (`/eliminar-cuenta/`)

Explica cómo eliminar la cuenta desde la app y aloja el formulario para quien
ya no puede entrar (A.8.6 del plan de mitigación; R61 en la app):

1. `/eliminar-cuenta/` pide el correo y llama a la Edge Function
   `request-account-deletion`, que responde siempre lo mismo, exista o no la
   cuenta, y solo si existe envía un enlace de un solo uso que vence en una
   hora.
2. El enlace lleva a `/eliminar-cuenta/confirmar/?token=…` (`&env=stg` en
   staging). La página revisa el enlace, muestra los negocios que se
   borrarían y, tras un clic, llama a `confirm-account-deletion`, que ejecuta
   la misma rutina que el botón de la app.

Las dos páginas usan `assets/eliminar-cuenta.js` y siguen las mismas reglas
de seguridad de `/recuperar/` (abajo): hosts de Supabase fijos en `ENVS`,
nada de la URL o de la respuesta escrito como HTML, la eliminación solo tras
un clic y nada dentro de un iframe ajeno. Su Content-Security-Policy agrega
`connect-src` a los dos proyectos de Supabase, y nada más. `confirmar/` no
se indexa (`robots.txt` y `noindex`).

## Página de recuperación (`/recuperar/`)

Sirve para que el link del correo de "olvidé mi contraseña" apunte a
`hermeskopio.com` (el mismo dominio del remitente) en vez de a
`<project-ref>.supabase.co`. La página muestra un botón "Continuar" que lleva
al endpoint de verificación de Supabase Auth, y desde ahí el flujo sigue igual
que con el link directo.

### Activarla

En el dashboard de Supabase (Authentication → Emails → Templates → "Reset
Password"), reemplazar `{{ .ConfirmationURL }}` en el enlace por:

- **prod**: `https://hermeskopio.com/recuperar/?token={{ .TokenHash }}&redirect_to={{ .RedirectTo }}`
- **staging**: `https://hermeskopio.com/recuperar/?env=stg&token={{ .TokenHash }}&redirect_to={{ .RedirectTo }}`

Probar primero en staging el flujo completo (pedir recuperación → abrir el
correo → "Continuar" → la app abre la pantalla de nueva contraseña) antes de
cambiar la plantilla de prod. Si algo falla, volver a `{{ .ConfirmationURL }}`
restaura el comportamiento anterior sin tocar este sitio.

### Reglas de seguridad — no romperlas

El token de recuperación pasa por esta página, así que quien controle lo que
se ejecuta en ella puede tomar cuentas.

- **Nada de terceros en este sitio**: ni analítica, ni fuentes externas, ni
  widgets. Cada página lleva una Content-Security-Policy que solo permite
  recursos del propio dominio; no relajarla.
- **El host de Supabase es fijo** (lista `ENVS` en `assets/recuperar.js`).
  Nunca leerlo de la URL: convertiría la página en un open redirect.
- **`redirect_to` solo se reenvía si coincide con un deep link conocido** del
  ambiente. Si se añade un esquema nuevo (p. ej. al separar iOS por ambiente),
  agregarlo a `ENVS`.
- **No escribir parámetros de la URL en el HTML.**
- **La redirección requiere un clic**, para que los escáneres de correo no
  consuman el token de un solo uso.
- **2FA** en la cuenta de GitHub que publica el sitio y en el registrador del
  dominio.

GitHub Pages no permite cabeceras HTTP propias, por eso la CSP y la política
de referrer van como etiquetas `<meta>`. Lo único que eso no cubre es
`frame-ancestors`; `recuperar.js` lo compensa negándose a habilitar el botón
si la página está dentro de un iframe.

## Enlaces de posts y negocios (`/post/`, `/negocio/` y sus `-stg`) y App Links

La app comparte un post como `https://hermeskopio.com/post/?id=<postId>`
(staging: `/post-stg/`). En Android, cada flavor declara un `intent-filter`
con `autoVerify` para su propia ruta, y Android lo verifica contra
`.well-known/assetlinks.json`: si el paquete y la huella SHA-256 de su firma
coinciden, el enlace abre la app directamente y estas páginas no se ven. La
app decide adónde llevarlo: al post si sigue vigente, al perfil del negocio si
ya caducó.

Un negocio se comparte igual, como `https://hermeskopio.com/negocio/?id=<negocioId>`
(staging: `/negocio-stg/`), y abre su perfil; si fue eliminado o bloqueado, la
app lleva al inicio con un aviso. `assetlinks.json` verifica el dominio, no la
ruta, así que no cambió al añadir estas páginas.

Las páginas solo se ven cuando la app no está instalada (o la verificación
falló). No tienen JavaScript ni leen el `id`: la API de Supabase no responde
sin sesión, así que no pueden mostrar el post ni el negocio.

Huellas en `assetlinks.json`:

- `com.hermeskopio.hermeskopio.stg`: el `debug.keystore` versionado en el repo
  de la app (`android/app/debug.keystore`), con el que se firma staging.
- `com.hermeskopio.hermeskopio.prod`: la clave de subida (`android/key.properties`).
  **Cuando la app se publique en Play con "Firma de apps de Google Play"**,
  hay que añadir también la huella de la clave de firma de la app (Play
  Console → Configuración → Integridad de la app); sin ella, las instalaciones
  desde Play no abren los enlaces.

Para comprobarlo en un teléfono:
`adb shell pm get-app-links com.hermeskopio.hermeskopio.prod`.

