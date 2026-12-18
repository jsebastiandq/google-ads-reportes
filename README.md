# Google Ads en Claude: informes de GL Mentoring

Pídele a Claude informes de **Google Ads** en lenguaje natural, con datos reales de las cuentas del MCC de GL Mentoring:

> *"Dame el informe completo de Friomax de los últimos 30 días"*

Claude consulta Google Ads y entrega un **dashboard HTML** con:
- KPIs con su variación frente al periodo anterior;
- gráficos;
- hallazgos priorizados con su acción recomendada;
- tablas de detalle.

Funciona en **Claude Desktop** (Mac y Windows) y en **Claude Code**. Usa el [MCP oficial de Google Ads](https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server).

> 🔒 **Solo lectura:** Claude no puede crear, pausar ni modificar nada en Google Ads. Las recomendaciones se aplican a mano.

## Empieza aquí

| Paso | Guía | Tiempo |
|---|---|---|
| 1. Instalar en tu equipo (una sola vez) | **[Instalación](docs/instalacion.md)** | unos 10 minutos |
| 2. Pedir informes | **[Uso](docs/uso.md)** | — |
| ¿Algo falla? | **[Problemas frecuentes](docs/problemas.md)** | — |

**Antes de instalar, el administrador debe haberte dado:**
- acceso al MCC **GL MENTORING AGENCIA** en Google Ads, con tu correo;
- el **archivo JSON** de acceso.

Si te falta algo, pídeselo.

---

## Para el administrador
Configuración en Google Cloud, altas y bajas de personas, y el mensaje para enviar al equipo: **[Guía del administrador](docs/guia-administrador.md)**.

## Contenido del repositorio

| Ruta | Para qué |
|---|---|
| `instalar.sh` / `instalar.ps1` | Instaladores para Mac y Windows |
| `dist/google-ads-reportes.zip` | La skill de informes, empaquetada para subirla a Claude Desktop |
| `docs/` | Guías: instalación, uso, problemas y administrador |
| `skills/google-ads-reportes/` | Código fuente de la skill: flujo, consultas, métricas y dashboard |
| `config/` | Configuración de solo lectura del servidor y MCP del plugin de Claude Code |
| `instalador/` | Scripts auxiliares: inicio de sesión en Google (Windows), configuración de Claude Desktop y empaquetado de la skill |
| `.claude-plugin/` | Manifiesto del plugin para Claude Code |
