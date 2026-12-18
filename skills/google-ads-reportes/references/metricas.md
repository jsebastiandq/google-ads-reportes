# Métricas: definiciones y cálculo

**Regla de oro.** Los ratios se calculan a partir de **totales agregados**, nunca promediando ratios de filas.

| Métrica | Fórmula | Formato |
|---|---|---|
| Costo | `sum(cost_micros) / 1e6` | moneda de la cuenta |
| Impresiones | `sum(impressions)` | entero |
| Clics | `sum(clicks)` | entero |
| CTR | `clics / impresiones` | % con 2 decimales |
| CPC promedio | `costo / clics` | moneda |
| Conversiones | `sum(conversions)` | 1 o 2 decimales; pueden ser fraccionales por la atribución |
| Tasa de conversión | `conversiones / clics` | % |
| CPA (costo por conversión) | `costo / conversiones` | moneda; "—" si no hay conversiones |
| Valor de conversiones | `sum(conversions_value)` | moneda; no está en micros |
| ROAS | `valor_conv / costo` | multiplicador, p. ej. `4,2x` |
| Cuota de impresiones (búsqueda) | `metrics.search_impression_share` | %; puede llegar como `< 0.1`, que se muestra "< 10 %" |
| Impr. perdidas por presupuesto | `search_budget_lost_impression_share` | % |
| Impr. perdidas por ranking | `search_rank_lost_impression_share` | % |

## Variación contra el periodo anterior
- Variación = `(actual − anterior) / anterior`. Si el valor anterior es 0, se muestra "nuevo" (o "—" si los dos valores son 0).
- "Mejor si": en costo, CPA y CPC, una **bajada** es buena. En clics, conversiones, CTR, tasa de conversión, ROAS y valor, una **subida** es buena. Indícalo con `mejor_si` en el JSON del informe, para que el dashboard pinte bien el delta.
- El costo es neutro: subir el gasto no es malo en sí mismo. Usa `mejor_si: "neutro"`.

## Advertencias
- **Los últimos 1 a 3 días** pueden tener conversiones incompletas por la ventana de atribución. Menciónalo si el periodo termina ayer.
- **Las conversiones dependen de la configuración** de acciones primarias o secundarias. `all_conversions` incluye todas.
- **Moneda y zona horaria**: usa las de la cuenta (`customer.currency_code` y `customer.time_zone`). Si informas varias cuentas con monedas distintas, no las sumes.
- **Quality Score**: va de 1 a 10 y es a nivel de keyword. Al resumirlo, pondéralo por impresiones.
