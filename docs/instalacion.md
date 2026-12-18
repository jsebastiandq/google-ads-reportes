# Instalación

Se hace **una sola vez** por computador y toma unos 10 minutos.

## Lo que necesitas

| Qué | Dónde lo consigues |
|---|---|
| Acceso al MCC **GL MENTORING AGENCIA** (497-944-8239) con tu correo | Te lo da el administrador desde Google Ads |
| El **archivo JSON** de acceso (`client_secret_….json`) | Te lo envía el administrador por un canal privado |
| **Claude Desktop** | <https://claude.ai/download> |
| Acceso a este repositorio en GitHub | Invitación del administrador |
| **Solo en Mac:** Homebrew | <https://brew.sh> |

> ⚠️ El archivo JSON es privado. **No lo reenvíes ni lo subas a ningún sitio**: ni a chats, ni a Drive compartido, ni a GitHub.

Durante la instalación te pedirán estos datos:

| Dato | Valor |
|---|---|
| ID del proyecto de Google Cloud | `gl-mentoring` |
| ID del MCC | `4979448239` |
| Archivo JSON | La ruta del archivo; puedes **arrastrarlo** a la ventana |

---

## Mac

1. **Descarga el repositorio.** Abre la app **Terminal** y ejecuta:
   ```bash
   git clone https://github.com/jsebastiandq/google-ads-reportes.git ~/google-ads-reportes
   ```
   Si no tienes `git`, en GitHub pulsa **Code → Download ZIP** y descomprímelo en tu carpeta de usuario con el nombre `google-ads-reportes`.
2. **Ejecuta el instalador:**
   ```bash
   bash ~/google-ads-reportes/instalar.sh
   ```
3. Escribe los 3 datos de la tabla anterior.
4. Sigue con **[Inicio de sesión en Google](#inicio-de-sesión-en-google)**.

## Windows

1. **Descarga el repositorio:** en GitHub pulsa **Code → Download ZIP** y descomprímelo, por ejemplo en `C:\Users\<tu-usuario>\google-ads-reportes`.
2. **Abre PowerShell en esa carpeta:** en el Explorador de archivos, clic derecho dentro de la carpeta → **Abrir en Terminal**.
3. **Ejecuta el instalador:**
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\instalar.ps1
   ```
4. Escribe los 3 datos de la tabla anterior. **No necesitas permisos de administrador:** si falta Python 3.12, el instalador lo instala solo para tu usuario.
5. Sigue con **[Inicio de sesión en Google](#inicio-de-sesión-en-google)**.

---

## Inicio de sesión en Google
El instalador abre el navegador:
1. Elige **tu** cuenta de Google, la que tiene acceso al MCC.
2. Aparecerá **"Google no ha verificado esta app"**. Es normal: la app **GL Mentoring** es de uso interno del equipo. Pulsa **Configuración avanzada** → **Ir a … (no seguro)**.
3. **Marca todas las casillas** de permisos (Google Ads y Google Cloud) y pulsa **Continuar**.
4. Cuando el navegador diga que la autenticación terminó, vuelve a la terminal. El instalador termina solo y muestra ✅ o `[OK]` en cada paso.

## Activar en Claude Desktop

1. **Reinicia Claude Desktop por completo.** Cerrar la ventana no basta:
   - **Mac:** `Cmd + Q`.
   - **Windows:** clic derecho en el icono de Claude en la bandeja del sistema (junto al reloj) → **Quit**.
2. **Abre Claude Desktop y comprueba** que, en un chat nuevo, el botón de herramientas (🔨 o ⚙️ junto al cuadro de texto) muestra **google-ads**.
3. **Sube la skill de informes** (recomendado: así Claude sabe armar el informe completo y el dashboard):
   1. Descarga [`dist/google-ads-reportes.zip`](../dist/google-ads-reportes.zip). No lo descomprimas.
   2. En Claude, abre **Configuración → Capacidades** y activa **Ejecución de código y creación de archivos**.
   3. En la sección **Skills**, pulsa **Subir skill** y elige el `.zip`.
4. **Prueba** en un chat nuevo: *"Lista las cuentas de Google Ads del MCC"*. La primera vez Claude pide permiso para usar la herramienta: elige **Permitir siempre**.

## Claude Code (opcional)
Si también usas Claude Code, después del instalador ejecuta dentro de `claude`:
```
/plugin marketplace add jsebastiandq/google-ads-reportes
/plugin install google-ads-reportes@jsdq-google-ads
```
Luego reinicia Claude Code **desde una terminal nueva**.

---

## Actualizar
Cuando el administrador avise de una versión nueva:
1. Descarga el repositorio de nuevo:
   - Mac: `cd ~/google-ads-reportes && git pull`
   - Windows: vuelve a descargar el ZIP.
2. Repite el instalador **sin volver a iniciar sesión**:
   - Mac: `bash instalar.sh --sin-login`
   - Windows: `.\instalar.ps1 -SinLogin`
3. Si la skill cambió, súbela de nuevo en **Configuración → Capacidades → Skills**.

## Desinstalar
1. En Claude Desktop, quita `google-ads` de la configuración: **Configuración → Desarrollador → Editar configuración**.
2. Cierra la sesión de Google:
   - Mac: `gcloud auth application-default revoke`.
   - Windows: borra `%APPDATA%\gcloud\application_default_credentials.json`.
   - En los dos casos puedes quitar el acceso desde <https://myaccount.google.com/permissions> → **GL Mentoring**.
