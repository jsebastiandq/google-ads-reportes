# Guía del administrador

Configuración en Google Cloud y en Google Ads para que el equipo use el MCP de Google Ads. El equipo **no entra a Google Cloud**: solo necesita acceso al MCC y el archivo JSON.

## Estado actual (diciembre de 2026)

| Elemento | Valor |
|---|---|
| Proyecto de Google Cloud | **GL Mentoring** (`gl-mentoring`), organización jsebastiandq.com |
| Google Ads API | Habilitada, nivel de acceso **Explorador** (2.880 operaciones/día en cuentas de producción) |
| Cliente OAuth | **Claude Code - Google Ads MCP**, tipo *App de escritorio*. El JSON está guardado en `credenciales/`, fuera de git. |
| MCC | **GL MENTORING AGENCIA**, `497-944-8239` |
| Pantalla de consentimiento | App **GL Mentoring**: **Externa, en producción**, sin verificar (límite de 100 usuarios). Página principal: `https://glmentoring.com`; política de privacidad: `https://glmentoring.com/politica-de-privacidad`. |

El mismo proyecto tiene otros clientes OAuth: *Forminator - GL Mentoring* y *n8n GL Mentoring*. Cualquier cambio en la pantalla de consentimiento también los afecta.

## Pantalla de consentimiento
Se publicó como **Externa, en producción** el 18 de diciembre de 2026, para que entren cuentas @gmail y @glmentoring.

- Cada persona verá una vez el aviso *"Google no ha verificado esta app"*. Lo acepta en **Configuración avanzada → Ir a … (no seguro)**.
- **No subas logotipo ni envíes la app a verificación:** para el equipo no hace falta.
- **Si falla n8n o Forminator al reconectarse:** en **[Público](https://console.cloud.google.com/auth/audience?project=gl-mentoring)** pulsa **Marcar como interno**. Ojo: eso vuelve a bloquear a las cuentas externas del equipo.

## Dar de alta a una persona (unos 2 minutos)
1. En **Google Ads**, dale acceso al MCC GL MENTORING AGENCIA (o solo a las cuentas que le correspondan). Usa su correo @gmail o @glmentoring. Para informes basta con el nivel **Solo lectura**.
2. En **GitHub**, invítala al repositorio privado: **Settings → Collaborators → Add people**, con permiso *Read*. Desde la terminal también sirve: `gh api -X PUT repos/jsebastiandq/google-ads-reportes/collaborators/<usuario> -f permission=pull`.
3. Envíale **por un canal privado** el JSON de `credenciales/` y el mensaje de bienvenida de abajo.
   - Ese JSON identifica a la *app*, no a una persona: con él nadie entra a las cuentas sin su propio login y sin acceso al MCC.
   - Aun así, no lo publiques.

**No hace falta darle ningún rol en Google Cloud.** El consumo de la API se carga al proyecto dueño del cliente OAuth.

### Mensaje de bienvenida (para copiar)

> Hola. Ya puedes pedirle a Claude informes de Google Ads de las cuentas de GL Mentoring.
>
> 1. Acepta la invitación de GitHub al repositorio **google-ads-reportes**.
> 2. Sigue la guía de instalación: https://github.com/jsebastiandq/google-ads-reportes/blob/main/docs/instalacion.md (unos 10 minutos).
> 3. Te envío aparte el archivo JSON de acceso. Es privado: no lo reenvíes ni lo subas a ningún sitio.
>
> Datos para el instalador: proyecto `gl-mentoring`, MCC `4979448239`.
> Al iniciar sesión verás "Google no ha verificado esta app": es normal. Pulsa *Configuración avanzada → Ir a … (no seguro)* y marca todas las casillas.

## Dar de baja a una persona
1. Quítale el acceso en Google Ads. Con eso, su sesión deja de traer datos aunque conserve el JSON.
2. Quítala del repositorio en GitHub.

## Si hay que cambiar el secreto del cliente
1. En **[Clientes](https://console.cloud.google.com/auth/clients?project=gl-mentoring)**, abre "Claude Code - Google Ads MCP", agrega un secreto nuevo y descarga el JSON.
2. Reparte el JSON nuevo.
3. Cada persona repite el instalador (con inicio de sesión).
4. Después, deshabilita el secreto anterior.

## Problemas frecuentes

| Síntoma que reporta alguien | Revisión |
|---|---|
| "Acceso bloqueado" o "Error 403: org_internal" en el login | La pantalla de consentimiento sigue **Interna**. |
| `USER_PERMISSION_DENIED` | Esa persona no tiene acceso al MCC o a esa cuenta en Google Ads. |
| `CLOUD_PROJECT_NOT_APPROVED_FOR_PRODUCTION` | Se perdió el nivel Explorador del proyecto. Revisa **APIs y servicios → Google Ads API → Niveles de acceso**. |
| `RESOURCE_EXHAUSTED` | Se superaron las 2.880 operaciones diarias del nivel Explorador. Pide el nivel Básico (requiere verificación de marca). |
