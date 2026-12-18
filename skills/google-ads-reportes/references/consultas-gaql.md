# Recetas de consultas para `search_search`

`search_search` **no recibe un GAQL en texto**: recibe parámetros estructurados.
Cada receta indica:
- `resource` (el recurso del FROM)
- `fields` (lista del SELECT)
- `conditions` (lista; se unen con AND)
- `orderings` (lista, p. ej. `"metrics.cost_micros DESC"`)
- `limit`

`{INICIO}` y `{FIN}` son fechas `AAAA-MM-DD`. `{CID}` es el customer_id de la cuenta, en 10 dígitos.

**Bloque de métricas base** (`M`), que se repite en casi todas las consultas:
```
metrics.impressions, metrics.clicks, metrics.cost_micros,
metrics.conversions, metrics.conversions_value
```

---

## 0. Cuentas del MCC y datos de la cuenta

**Cuentas cliente bajo el MCC.** Usa `customer_id` = ID del MCC (`GOOGLE_ADS_LOGIN_CUSTOMER_ID`).
- resource: `customer_client`
- fields: `customer_client.id`, `customer_client.descriptive_name`, `customer_client.manager`, `customer_client.status`, `customer_client.level`, `customer_client.currency_code`, `customer_client.time_zone`
- conditions: `customer_client.status = 'ENABLED'`
- orderings: `customer_client.descriptive_name ASC`

Las filas con `manager = true` son sub-MCC; el informe se hace sobre las cuentas con `manager = false`.

**Datos de una cuenta**
- resource: `customer`
- fields: `customer.id`, `customer.descriptive_name`, `customer.currency_code`, `customer.time_zone`

## 1. KPIs y tendencia diaria

**Tendencia diaria**
- resource: `customer`
- fields: `segments.date` + M + `metrics.all_conversions`
- conditions: `segments.date BETWEEN '{INICIO}' AND '{FIN}'`
- orderings: `segments.date ASC`

**Totales del periodo anterior.** Es la misma consulta, sin `segments.date` en `fields` y con las fechas de comparación. Devuelve una sola fila.

**Totales del periodo actual.** Suma la tendencia diaria o repite la consulta sin `segments.date`.

## 2. Campañas
- resource: `campaign`
- fields: `campaign.id`, `campaign.name`, `campaign.status`, `campaign.primary_status`, `campaign.advertising_channel_type`, `campaign.bidding_strategy_type`, `campaign_budget.amount_micros` + M + `metrics.search_impression_share`, `metrics.search_budget_lost_impression_share`, `metrics.search_rank_lost_impression_share`
- conditions: `segments.date BETWEEN '{INICIO}' AND '{FIN}'`, `campaign.status != 'REMOVED'`
- orderings: `metrics.cost_micros DESC`
- limit: 100

Las métricas de cuota de impresiones solo aplican a campañas de búsqueda; en las demás llegan vacías. Para la variación por campaña, repite la consulta con el periodo anterior y cruza por `campaign.id`.

## 3. Grupos de anuncios
- resource: `ad_group`
- fields: `ad_group.id`, `ad_group.name`, `ad_group.status`, `campaign.name` + M
- conditions: rango de fechas, `ad_group.status != 'REMOVED'`
- orderings: `metrics.cost_micros DESC`
- limit: 100

## 4. Anuncios
- resource: `ad_group_ad`
- fields: `ad_group_ad.ad.id`, `ad_group_ad.ad.type`, `ad_group_ad.ad.final_urls`, `ad_group_ad.ad_strength`, `ad_group_ad.status`, `ad_group_ad.ad.responsive_search_ad.headlines`, `campaign.name`, `ad_group.name` + M
- conditions: rango de fechas, `ad_group_ad.status != 'REMOVED'`
- orderings: `metrics.cost_micros DESC`
- limit: 50

En la tabla, muestra solo los 2 o 3 primeros titulares del RSA; no copies el objeto completo.

## 5. Keywords y Quality Score
- resource: `keyword_view`
- fields: `ad_group_criterion.keyword.text`, `ad_group_criterion.keyword.match_type`, `ad_group_criterion.status`, `ad_group_criterion.quality_info.quality_score`, `ad_group_criterion.quality_info.creative_quality_score`, `ad_group_criterion.quality_info.post_click_quality_score`, `ad_group_criterion.quality_info.search_predicted_ctr`, `campaign.name`, `ad_group.name` + M
- conditions: rango de fechas, `ad_group_criterion.status != 'REMOVED'`
- orderings: `metrics.cost_micros DESC`
- limit: 200

Componentes de calidad: `BELOW_AVERAGE` = bajo, `AVERAGE` = promedio, `ABOVE_AVERAGE` = alto. Si `quality_score` llega vacío, la keyword tiene muy pocas impresiones.

## 6. Términos de búsqueda

**Principales por gasto**
- resource: `search_term_view`
- fields: `search_term_view.search_term`, `search_term_view.status`, `campaign.name`, `ad_group.name` + M
- conditions: rango de fechas
- orderings: `metrics.cost_micros DESC`
- limit: 200

**Candidatos a negativas.** Es la misma consulta con condiciones extra:
- `metrics.conversions = 0`
- `metrics.cost_micros > {UMBRAL}`, donde el umbral es aproximadamente 2 veces el CPA promedio en micros, o 1 vez el CPC × 10 si la cuenta no tiene conversiones.

`search_term_view.status`: `ADDED` ya es keyword, `EXCLUDED` ya es negativa, `NONE` aún no tiene acción.

## 7. Dispositivos
- resource: `customer`
- fields: `segments.device` + M
- conditions: rango de fechas

## 8. Geografía
- resource: `geographic_view`
- fields: `geographic_view.country_criterion_id`, `geographic_view.location_type`, `segments.geo_target_region` + M
- conditions: rango de fechas
- orderings: `metrics.cost_micros DESC`
- limit: 50

Para ver ciudades, usa `segments.geo_target_city` en lugar de la región. Los valores llegan como `geoTargetConstants/NNNN`. Para obtener sus nombres:
- resource: `geo_target_constant`
- fields: `geo_target_constant.id`, `geo_target_constant.name`, `geo_target_constant.canonical_name`
- conditions: `geo_target_constant.resource_name IN ('geoTargetConstants/NNNN', ...)`

Usa `customer_id` = la misma cuenta.

## 9. Horario
- resource: `customer`
- fields: `segments.day_of_week`, `segments.hour_of_day` + M
- conditions: rango de fechas

Agrega por día de la semana y por hora para los gráficos. Usa la matriz completa solo para hallazgos.

---

## Errores típicos de GAQL
- **`PROHIBITED_SEGMENT_WITH_METRIC` / campos incompatibles.** Consulta la compatibilidad con `metadata_get_resource_metadata` usando el `resource`.
- **Filtros con `metrics.*`.** Funcionan en `conditions`, pero el filtro se aplica después de agregar.
- **Fechas.** `segments.date` en `conditions` necesita `BETWEEN` o `DURING`. Si usas `segments.date` en `fields`, también necesitas un rango de fechas.
