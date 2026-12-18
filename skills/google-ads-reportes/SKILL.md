---
name: google-ads-reportes
description: Genera informes detallados de Google Ads (rendimiento de cuenta, campañas, grupos de anuncios, anuncios, keywords y Quality Score, términos de búsqueda, dispositivos, geografía y horarios) leyendo datos del MCP oficial de Google Ads, y los entrega como un dashboard HTML con KPIs, gráficos, tablas y recomendaciones. Úsala siempre que el usuario pida un informe, reporte, análisis, auditoría o resumen de Google Ads / AdWords, pregunte cómo van sus campañas, cuánto se gastó, CPA, ROAS, conversiones o keywords, o quiera revisar una cuenta del MCC, aunque no diga "skill" ni "MCP".
---

# Informes de Google Ads (solo lectura)

Esta skill usa el servidor MCP oficial de Google Ads (`google-ads-mcp`), configurado en **modo solo lectura**. Las herramientas disponibles son:

| Herramienta | Uso |
|---|---|
| `customers_list_accessible_customers` | IDs de cuentas a las que el usuario tiene acceso |
| `search_search` | Consultas GAQL estructuradas: `customer_id`, `resource`, `fields`, `conditions`, `orderings`, `limit`, `login_customer_id` |
| `metadata_get_resource_metadata` | Campos seleccionables, filtrables y ordenables de un recurso |

Los nombres pueden llegar con prefijo del servidor (p. ej. `mcp__plugin_google-ads-reportes_google-ads__search_search`).

`search_search` arma `SELECT {fields} FROM {resource} WHERE {conditions unidas con AND} ORDER BY {orderings} LIMIT {limit}`. Devuelve una lista de filas planas cuyas claves son las rutas de los campos (`"campaign.name"`, `"metrics.cost_micros"`, …).

## Reglas

- **Nunca intentes modificar nada** (crear, pausar, editar presupuestos, negativas, etiquetas). Si el usuario lo pide, explícale que esta integración es de solo lectura y entrégale la recomendación para que la aplique en Google Ads.
- `customer_id` siempre va en 10 dígitos, sin guiones.
- Pon siempre `limit` en tablas grandes (keywords, términos de búsqueda, anuncios) y filtra por fecha.
- Si dudas de un campo o de su compatibilidad, consulta `metadata_get_resource_metadata` antes de adivinar.
- El dinero viene en **micros**: divide `cost_micros`, `average_cpc`, `cpc_bid_micros`, etc. entre 1.000.000.
- Los datos son de clientes: no los envíes a servicios externos. El HTML se guarda localmente y solo se publica si el usuario lo pide.

## Flujo

### 0. Dónde estás
Esta skill funciona en dos entornos:
- **Claude Code** (terminal o pestaña Code): tienes Bash y archivos locales. La carpeta de la skill es `${CLAUDE_PLUGIN_ROOT}/skills/google-ads-reportes` (o la carpeta donde está este `SKILL.md`).
- **Claude Desktop o claude.ai (chat):** el MCP corre en el equipo del usuario, pero los scripts de la skill se ejecutan en el entorno de ejecución de código de Claude, si está activado. No hay Bash local.

### 1. Preflight
Si las herramientas de Google Ads (`customers_list_accessible_customers`, `search_search`) no aparecen o fallan al autenticar:
- **En Claude Code:** ejecuta `bash "<carpeta de la skill>/scripts/check_setup.sh"` y explica el paso que falta según el resultado.
- **En Claude Desktop:** pide al usuario que ejecute de nuevo el instalador del repositorio: `bash instalar.sh` en Mac, o `powershell -ExecutionPolicy Bypass -File .\instalar.ps1` en Windows. Después debe **cerrar Claude Desktop por completo y volver a abrirlo**.
- **Errores de autorización de Google** (consentimiento, acceso al MCC, nivel de acceso): los resuelve el administrador, con `docs/guia-administrador.md` del repositorio.

Los errores comunes están en `references/troubleshooting.md`.

### 2. Identificar la cuenta
1. Consulta `customer_client` desde el MCC (el ID está en `GOOGLE_ADS_LOGIN_CUSTOMER_ID`) para listar las cuentas con su nombre. La receta está en `references/consultas-gaql.md`, sección 0.
2. Si el usuario dio un nombre, búscalo sin distinguir mayúsculas. Si hay varias coincidencias o ninguna, muestra la lista y pregunta cuál usar.
3. Toma `currency_code` y `time_zone` de la cuenta: los necesitarás para dar formato.

### 3. Alcance
- **Periodo por defecto:** últimos 30 días completos (sin incluir hoy) **comparados con los 30 días anteriores**. Respeta el periodo que indique el usuario.
- Usa fechas explícitas `segments.date BETWEEN 'AAAA-MM-DD' AND 'AAAA-MM-DD'`. Así el periodo de comparación es exacto.
- **Tipo de informe:** si el usuario no lo dice, haz el **informe completo**.

| Tipo | Secciones de `consultas-gaql.md` |
|---|---|
| Resumen de cuenta | 1 (KPIs + tendencia diaria) |
| Campañas | 1, 2 |
| Grupos de anuncios y anuncios | 3, 4 |
| Keywords y Quality Score | 5 |
| Términos de búsqueda | 6 |
| Dispositivos, geografía y horario | 7, 8, 9 |
| Informe completo | 1 a 9 |

### 4. Extraer datos
- Ejecuta las consultas de las secciones que tocan. Las que no dependen entre sí pueden ir en paralelo.
- Si una consulta falla por un campo incompatible, revisa con `metadata_get_resource_metadata`, ajústala y repítela. No abandones la sección.

### 5. Normalizar y calcular
Aplica `references/metricas.md`:
- Micros a moneda.
- CTR, CPC, CPA, ROAS y tasa de conversión, calculados desde los totales, **nunca promediando ratios**.
- Variación contra el periodo anterior.
- Redondeo coherente.

Antes de presentar, confirma que la suma de costo por campaña cuadra con el costo total de la cuenta.

### 6. Hallazgos y recomendaciones
Escribe entre 4 y 10 hallazgos priorizados (`alta`, `media`, `baja`), cada uno con su **evidencia numérica** y una **acción concreta**. Revisa al menos esto:
- Gasto sin conversiones: keywords y términos de búsqueda con costo alto y 0 conversiones, como candidatos a negativas.
- Campañas limitadas por presupuesto, o con mucha cuota de impresiones perdida por presupuesto o por ranking.
- Keywords con Quality Score de 5 o menos y gasto relevante. Indica qué componente falla.
- Dispositivos, ubicaciones o franjas horarias con un CPA muy superior al promedio.
- Cambios grandes contra el periodo anterior: más de ±20 % en costo, conversiones o CPA.
- Anuncios o activos con bajo rendimiento comparados con sus pares.

No inventes causas. Si algo es hipótesis, dilo.

### 7. Generar el dashboard
1. Escribe el JSON del informe siguiendo el esquema de `references/esquema-informe.md`.
2. Renderízalo con `scripts/render_dashboard.py`. Solo usa la librería estándar de Python 3.9+. Genera un HTML autocontenido, sin dependencias externas, con modo claro/oscuro y tablas ordenables.
   - **En Claude Code:** guarda el JSON en `./informes/<cuenta-slug>_<AAAA-MM-DD>.json` y ejecuta:
     ```bash
     python3 "<carpeta de la skill>/scripts/render_dashboard.py" ./informes/<cuenta-slug>_<AAAA-MM-DD>.json
     ```
     Luego ábrelo con `open <ruta.html>` en macOS o `start <ruta.html>` en Windows.
   - **En Claude Desktop o claude.ai:** usa la ejecución de código. Copia los archivos de la skill al entorno, escribe el JSON, ejecuta `python3 scripts/render_dashboard.py informe.json -o <cuenta-slug>_<AAAA-MM-DD>.html` y entrega el `.html` como **archivo descargable**. Si la ejecución de código no está disponible, entrega el informe como un artifact HTML con la misma estructura: KPIs, hallazgos, gráficos y tablas.
3. En el chat, da un resumen corto: los KPIs principales con su variación y los 3 hallazgos más importantes, con la ruta o el enlace del archivo.
4. Ofrece publicarlo como artifact privado para compartirlo con el equipo. Hazlo solo si el usuario acepta, porque contiene datos del cliente.
