# Problemas frecuentes

## Durante la instalación

| Síntoma | Solución |
|---|---|
| **Mac:** "Falta Homebrew" | Instálalo desde <https://brew.sh> y repite el instalador. |
| **Windows:** "Falta winget" | Instala **App Installer** desde Microsoft Store y repite. |
| **Windows:** "la ejecución de scripts está deshabilitada" | Usa exactamente `powershell -ExecutionPolicy Bypass -File .\instalar.ps1`. |
| **Windows:** se queda en "El instalador solicitará que se ejecute como administrador" | Tienes una versión anterior del instalador. Cancela con `Ctrl + C`, descarga el repositorio de nuevo y repite: la versión actual no pide permisos de administrador. |
| Se queda quieto después de `[OK] Python 3.12` o de "Descargando e instalando el servidor" | Está descargando unos 100 MB. Espera hasta 10 minutos sin cerrar la ventana. Si tienes texto seleccionado en PowerShell, pulsa `Enter`: seleccionar texto pausa el programa. |
| **Windows:** "No se pudo instalar Python 3.12" | Instálalo desde <https://www.python.org/downloads/> marcando **Add python.exe to PATH** y repite el instalador. |
| "Ese JSON no es un cliente OAuth de tipo 'App de escritorio'" | El archivo no es el correcto. Pide al administrador el JSON de **Claude Code - Google Ads MCP**. |
| **"Acceso bloqueado"** o **"Error 403: org_internal"** en el navegador | Avisa al administrador: la app de Google no está publicada para cuentas externas. |
| **"Acceso bloqueado: el administrador de tu organización…"** con un correo de empresa | Tu empresa bloquea apps externas. El administrador de Google Workspace de tu dominio debe marcar la app como *De confianza* (ver la [guía del administrador](guia-administrador.md)). |
| Olvidaste marcar alguna casilla de permisos | Repite el instalador y marca **todas** las casillas. |

## En Claude

| Síntoma | Solución |
|---|---|
| Claude Desktop no muestra **google-ads** | Ciérralo **por completo** (Mac: `Cmd+Q`; Windows: bandeja → Quit) y ábrelo. Si sigue igual, repite el instalador. |
| **Windows:** el instalador dijo `Listo` pero Claude Desktop no muestra **google-ads** | Descarga el repositorio de nuevo y ejecuta `.\instalar.ps1 -SinLogin`: escribe la configuración en todas las carpetas que puede leer Claude. Luego cierra Claude desde la bandeja (**Quit**) y ábrelo. Para comprobarlo: **Configuración → Desarrollador**. Ahí debe aparecer `google-ads`; si aparece con error, revisa `mcp-server-google-ads.log`. En la versión de Microsoft Store está en `%LOCALAPPDATA%\Packages\Claude_*\LocalCache\Local\Claude\logs`; en las demás, en la carpeta `logs` dentro de `%APPDATA%\Claude`. |
| `USER_PERMISSION_DENIED` o "no tienes acceso a la cuenta" | Tu correo no tiene acceso a esa cuenta en Google Ads. Pídeselo al administrador. |
| `invalid_grant`, "Token has been expired or revoked" o "sesión expirada" | Repite el instalador (con inicio de sesión). |
| `ACCESS_TOKEN_SCOPE_INSUFFICIENT` | Al iniciar sesión no marcaste todas las casillas. Repite el instalador. |
| `RESOURCE_EXHAUSTED` | El equipo superó la cuota diaria de consultas. Espera al día siguiente y avisa al administrador. |
| `CLOUD_PROJECT_NOT_APPROVED_FOR_PRODUCTION` | Avisa al administrador: el proyecto perdió el nivel de acceso de la API. |
| Claude no encuentra la cuenta que nombraste | Pide "Lista las cuentas de Google Ads del MCC" y usa el nombre exacto. |
| El informe sale como texto y no como dashboard | Revisa que la skill esté subida y que **Ejecución de código y creación de archivos** esté activada (Configuración → Capacidades). |

## Comprobar la instalación
- **Mac:** `bash ~/google-ads-reportes/skills/google-ads-reportes/scripts/check_setup.sh`
- **Windows:** repite el instalador con `-SinLogin`: al final verifica la sesión de Google.
- **Solo la sesión de Google (Mac o Windows):** ejecuta `instalador/login_google.py --verificar` con el Python del servidor. El instalador lo hace al final.

Si nada de esto lo resuelve, envía al administrador el mensaje de error completo y una captura de pantalla. **No incluyas el archivo JSON.**
