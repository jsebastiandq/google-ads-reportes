# Google Ads en Claude: informes de GL Mentoring

Conecta Claude con **Google Ads** mediante el [MCP oficial de Google](https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server), en **modo solo lectura**, para pedir informes en lenguaje natural. Los informes se entregan como un **dashboard HTML** con KPIs, gráficos, hallazgos y tablas.

Funciona en **Claude Desktop** (Mac y Windows) y en **Claude Code**.

> **Solo lectura:** Claude no puede crear, pausar ni modificar nada en las cuentas. Las recomendaciones se aplican a mano en Google Ads.

---

## Instalación (unos 10 minutos, una sola vez)

### Antes de empezar
1. **Acceso al MCC "GL MENTORING AGENCIA"** (497-944-8239) en Google Ads con tu correo, sea @gmail o @glmentoring. Si no lo tienes, pídeselo al administrador.
2. **El archivo JSON del cliente OAuth.** Te lo comparte el administrador por un canal privado. **No lo reenvíes ni lo subas a ningún sitio.**
3. **Claude Desktop** instalado: <https://claude.ai/download>.
4. **Solo en Mac:** [Homebrew](https://brew.sh).

### Paso 1. Descargar este repositorio
- **Mac:** `git clone https://github.com/jsebastiandq/google-ads-reportes.git ~/google-ads-reportes`
- **Windows (o si no tienes git):** en GitHub, pulsa **Code → Download ZIP** y descomprímelo, por ejemplo en `C:\Users\<tu-usuario>\google-ads-reportes`.

### Paso 2. Ejecutar el instalador
Los datos que pide son:

| Dato | Valor |
|---|---|
| ID del proyecto de Google Cloud | `gl-mentoring` |
| ID del MCC | `4979448239` |
| Archivo JSON | El que te dio el administrador (puedes **arrastrarlo** a la ventana) |

**Mac**: en la Terminal:
```bash
bash ~/google-ads-reportes/instalar.sh
```

**Windows**: abre **PowerShell** en la carpeta del repositorio (en el Explorador: clic derecho → *Abrir en Terminal*) y ejecuta:
```powershell
powershell -ExecutionPolicy Bypass -File .\instalar.ps1
```

El instalador:
1. Instala lo que falte (Python 3.12, Google Cloud SDK y el servidor MCP).
2. Abre el navegador para que entres con **tu** cuenta de Google. Durante ese paso:
   - Si aparece *"Google no ha verificado esta app"*, es normal: la app es de GL Mentoring. Pulsa **Configuración avanzada → Ir a … (no seguro)**.
   - **Marca todas las casillas** de permisos.
3. Configura Claude Desktop.

### Paso 3. Reiniciar Claude Desktop
Ciérralo **por completo** y vuelve a abrirlo:
- **Mac:** `Cmd + Q`.
- **Windows:** clic derecho en el icono de la bandeja del sistema → **Quit**.

En un chat nuevo, el icono de herramientas debe mostrar **google-ads**. La primera vez que Claude use una herramienta te pedirá permiso: acepta.

### Paso 4. Subir la skill de informes (recomendado)
La skill le enseña a Claude a armar informes completos y el dashboard.
1. Descarga [`dist/google-ads-reportes.zip`](dist/google-ads-reportes.zip).
2. En Claude, ve a **Configuración → Capacidades** y activa **Ejecución de código y creación de archivos**.
3. En la sección **Skills**, pulsa **Subir skill** y elige el `.zip`.

---

## Uso
Ejemplos de lo que puedes pedir:
- "Lista las cuentas de Google Ads del MCC"
- "Dame el informe completo de **Friomax** de los últimos 30 días"
- "¿Cómo van las campañas de **Nisa Stores Colombia** este mes comparado con el anterior?"
- "Términos de búsqueda que gastan sin convertir en **Ilumeco**, últimos 14 días"
- "Keywords con Quality Score bajo en **Campos de Paz**"

### Claude Code (opcional)
Si usas Claude Code, instala también el plugin:
```
/plugin marketplace add jsebastiandq/google-ads-reportes
/plugin install google-ads-reportes@jsdq-google-ads
```

---

## Si algo falla

| Problema | Solución |
|---|---|
| Claude Desktop no muestra `google-ads` | Ciérralo **por completo** y ábrelo de nuevo. Si sigue sin aparecer, repite el instalador. |
| "Acceso bloqueado" durante el login | Avisa al administrador: la app OAuth aún no está publicada para cuentas externas. |
| `USER_PERMISSION_DENIED` | Tu correo no tiene acceso al MCC en Google Ads. Pídeselo al administrador. |
| La sesión de Google expiró | Repite el instalador. |
| Cambiar datos sin volver a iniciar sesión | Mac: `bash instalar.sh --sin-login` · Windows: `.\instalar.ps1 -SinLogin` |

Más casos en [`troubleshooting.md`](skills/google-ads-reportes/references/troubleshooting.md). Si eres el administrador, consulta [`docs/guia-administrador.md`](docs/guia-administrador.md).

## Contenido del repositorio

| Ruta | Para qué |
|---|---|
| `instalar.sh` / `instalar.ps1` | Instaladores para Mac y Windows |
| `instalador/` | Configuración de Claude Desktop y empaquetado de la skill |
| `config/tools_config.yaml` | Solo lectura: activa únicamente `customers`, `search` y `metadata` |
| `config/mcp.json` | MCP del plugin de Claude Code |
| `skills/google-ads-reportes/` | La skill (flujo, consultas, métricas y dashboard) |
| `dist/google-ads-reportes.zip` | La skill empaquetada para Claude Desktop |
