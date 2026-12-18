# Esquema del JSON del informe (`render_dashboard.py`)

Todos los valores numéricos van **ya normalizados**: moneda en unidades (no micros) y porcentajes como fracción (`0.034` = 3,4 %).

```json
{
  "titulo": "Informe Google Ads · Cuenta Ejemplo",
  "cuenta": { "nombre": "Cuenta Ejemplo", "id": "1234567890", "moneda": "COP", "zona_horaria": "America/Bogota" },
  "periodo": { "inicio": "2026-11-15", "fin": "2026-12-14",
               "comparacion_inicio": "2026-10-16", "comparacion_fin": "2026-11-14" },
  "generado": "2026-12-15",
  "resumen": "Dos o tres frases con la lectura general del periodo.",

  "kpis": [
    { "etiqueta": "Costo", "valor": 12500000, "anterior": 11000000, "formato": "moneda", "mejor_si": "neutro" },
    { "etiqueta": "Conversiones", "valor": 340, "anterior": 300, "formato": "decimal", "mejor_si": "mayor" },
    { "etiqueta": "CPA", "valor": 36764, "anterior": 36666, "formato": "moneda", "mejor_si": "menor" },
    { "etiqueta": "CTR", "valor": 0.052, "anterior": 0.049, "formato": "porcentaje", "mejor_si": "mayor" }
  ],

  "graficos": [
    { "titulo": "Costo diario", "tipo": "linea", "formato": "moneda",
      "categorias": ["2026-11-15", "2026-11-16"],
      "series": [ { "nombre": "Costo", "valores": [410000, 395000] } ] },
    { "titulo": "Costo por campaña", "tipo": "barras", "formato": "moneda",
      "categorias": ["Search - Marca", "PMax - Tienda"],
      "series": [ { "nombre": "Costo", "valores": [5200000, 4100000] } ] }
  ],

  "hallazgos": [
    { "prioridad": "alta", "titulo": "Términos sin conversión con alto gasto",
      "detalle": "12 términos suman $1.840.000 sin conversiones (15 % del gasto).",
      "accion": "Revisar y añadir como negativas: 'gratis', 'empleo', …" }
  ],

  "tablas": [
    { "titulo": "Campañas", "descripcion": "Ordenadas por costo",
      "columnas": [
        { "clave": "campana", "etiqueta": "Campaña", "formato": "texto" },
        { "clave": "costo", "etiqueta": "Costo", "formato": "moneda" },
        { "clave": "conv", "etiqueta": "Conv.", "formato": "decimal" },
        { "clave": "cpa", "etiqueta": "CPA", "formato": "moneda" },
        { "clave": "is", "etiqueta": "Cuota impr.", "formato": "porcentaje" }
      ],
      "filas": [ { "campana": "Search - Marca", "costo": 5200000, "conv": 180, "cpa": 28888, "is": 0.81 } ] }
  ],

  "notas": ["Las conversiones de los últimos 3 días pueden estar incompletas."]
}
```

## Campos
- **formato**: `moneda`, `entero`, `decimal` (2 decimales), `porcentaje` (fracción), `multiplicador` (ROAS, `4,2x`) o `texto`. Un valor `null` se muestra como "—".
- **mejor_si**: `mayor`, `menor` o `neutro`. Define el color del delta. Sin `anterior`, no se muestra ningún delta.
- **graficos.tipo**:
  - `linea`: tendencias en el tiempo, de 1 a 4 series. **No mezcles escalas**: costo y conversiones van en gráficos separados.
  - `barras`: comparación entre categorías, horizontal, hasta 15 categorías y de 1 a 3 series.
- **hallazgos.prioridad**: `alta`, `media` o `baja`. Escríbelos ordenados por prioridad.
- **tablas**: la primera columna es el nombre de la fila. Pon un máximo de 200 filas por tabla.

## Informe completo recomendado
- **KPIs:** costo, clics, CTR, CPC, conversiones, tasa de conversión, CPA, valor y ROAS (este último si hay valor).
- **Gráficos:**
  - Costo diario.
  - Conversiones diarias.
  - Costo por campaña.
  - CPA por dispositivo.
  - Costo por día de la semana.
- **Tablas:** campañas, grupos de anuncios, keywords (con QS), términos de búsqueda, candidatos a negativas, anuncios, geografía y dispositivos.
