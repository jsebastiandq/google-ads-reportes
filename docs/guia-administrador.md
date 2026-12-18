# Guía del administrador

Configuración en Google Cloud y en Google Ads para que el equipo use el MCP de Google Ads. El equipo **no entra a Google Cloud**: solo necesita acceso al MCC y el archivo JSON.

## Estado actual (diciembre de 2026)

| Elemento | Valor |
|---|---|
| Proyecto de Google Cloud | **GL Mentoring** (`gl-mentoring`), organización jsebastiandq.com |
| Google Ads API | Habilitada, nivel de acceso **Explorador** (2.880 operaciones/día en cuentas de producción) |
| Cliente OAuth | **Claude Code - Google Ads MCP**, tipo *App de escritorio*. El JSON está guardado en `credenciales/`, fuera de git. |
| MCC | **GL MENTORING AGENCIA**, `497-944-8239` |
| Pantalla de consentimiento | ⚠️ **Interna**. Hay que pasarla a **Externa, en producción** (ver abajo). Mientras esté Interna, solo pueden entrar cuentas de jsebastiandq.com. |

El mismo proyecto tiene otros clientes OAuth: *Forminator - GL Mentoring* y *n8n GL Mentoring*. Cualquier cambio en la pantalla de consentimiento también los afecta.

## Pendiente: publicar la pantalla de consentimiento como Externa
Es necesario porque el equipo usa cuentas @gmail y @glmentoring.

1. En **[Información de la marca](https://console.cloud.google.com/auth/branding?project=gl-mentoring)** completa:
   - **Nombre de la app.** Hoy dice "n8n GL Mentoring". Un nombre más general, como "GL Mentoring", sirve para todos los clientes.
   - **Página principal de la aplicación**, por ejemplo `https://glmentoring.com`.
   - **Política de privacidad**, por ejemplo `https://glmentoring.com/politica-de-privacidad`.
   - **Dominios autorizados:** el dominio de esas URLs.
   - No subas logotipo: obligaría a verificar la app.
2. En **[Público](https://console.cloud.google.com/auth/audience?project=gl-mentoring)** pulsa **Marcar como externo**, elige **En producción** y confirma.
3. **No envíes la app a verificación.** Para menos de 100 usuarios no hace falta. Cada persona verá una vez el aviso *"Google no ha verificado esta app"* y lo acepta.

**Si después falla n8n o Forminator al reconectarse:** vuelve a **Interno** desde la misma página de **Público** y avisa.

## Dar de alta a una persona (unos 2 minutos)
1. En **Google Ads**, dale acceso al MCC GL MENTORING AGENCIA (o solo a las cuentas que le correspondan). Usa su correo @gmail o @glmentoring. Para informes basta con el nivel **Solo lectura**.
2. Envíale **por un canal privado** el JSON de `credenciales/`, junto con el enlace al repositorio.
   - Ese JSON identifica a la *app*, no a una persona: con él nadie entra a las cuentas sin su propio login y sin acceso al MCC.
   - Aun así, no lo publiques.

**No hace falta darle ningún rol en Google Cloud.** El consumo de la API se carga al proyecto dueño del cliente OAuth.

## Dar de baja a una persona
Quítale el acceso en Google Ads. Con eso, su sesión deja de traer datos aunque conserve el JSON.

## Si hay que cambiar el secreto del cliente
1. En **[Clientes](https://console.cloud.google.com/auth/clients?project=gl-mentoring)**, abre "Claude Code - Google Ads MCP", agrega un secreto nuevo y descarga el JSON.
2. Reparte el JSON nuevo.
3. Cada persona repite el instalador.
4. Después, deshabilita el secreto anterior.

## Problemas frecuentes

| Síntoma que reporta alguien | Revisión |
|---|---|
| "Acceso bloqueado" o "Error 403: org_internal" en el login | La pantalla de consentimiento sigue **Interna**. |
| `USER_PERMISSION_DENIED` | Esa persona no tiene acceso al MCC o a esa cuenta en Google Ads. |
| `CLOUD_PROJECT_NOT_APPROVED_FOR_PRODUCTION` | Se perdió el nivel Explorador del proyecto. Revisa **APIs y servicios → Google Ads API → Niveles de acceso**. |
| `RESOURCE_EXHAUSTED` | Se superaron las 2.880 operaciones diarias del nivel Explorador. Pide el nivel Básico (requiere verificación de marca). |
