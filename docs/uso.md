# Uso

Habla con Claude como con un analista. Basta con decir **la cuenta**, **el periodo** y **qué quieres ver**.

## Ejemplos

**Explorar**
- "Lista las cuentas de Google Ads del MCC"
- "¿Qué cuentas gastaron más este mes?"

**Informes**
- "Dame el informe completo de **Friomax** de los últimos 30 días"
- "Informe de campañas de **Nisa Stores Colombia** de noviembre comparado con octubre"
- "Resumen de **Ilumeco** de la última semana"

**Análisis puntuales**
- "Términos de búsqueda que gastan sin convertir en **Campos de Paz**, últimos 14 días"
- "Keywords con Quality Score bajo en **Medicenfer**"
- "¿En qué dispositivo y a qué hora es más barato el CPA de **Friomax**?"
- "¿Qué campañas de **Ilumeco** están limitadas por presupuesto?"

## Tipos de informe

| Si pides… | Claude revisa… |
|---|---|
| **Resumen** | KPIs y tendencia diaria |
| **Campañas** | Gasto, conversiones, CPA, ROAS y cuota de impresiones por campaña |
| **Grupos de anuncios y anuncios** | Rendimiento y fuerza de los anuncios |
| **Keywords** | Rendimiento y Quality Score con sus componentes |
| **Términos de búsqueda** | Qué buscó la gente y candidatos a palabras negativas |
| **Dispositivos, geografía y horario** | Dónde y cuándo rinde mejor |
| **Informe completo** (por defecto) | Todo lo anterior |

Si no indicas el periodo, Claude usa los **últimos 30 días** comparados con los 30 anteriores.

## El dashboard
Cada informe se entrega como un archivo `.html` que abres en el navegador. Incluye:
- **KPIs** con flecha de variación: verde si mejora, rojo si empeora;
- **hallazgos y recomendaciones** ordenados por prioridad;
- **gráficos** (pasa el mouse para ver los valores; "Ver datos" muestra la tabla);
- **tablas** que se ordenan al hacer clic en el encabezado.

Dónde aparece según la app:
- **Claude Desktop:** como archivo descargable en el chat.
- **Claude Code:** en la carpeta `informes/` de donde estés trabajando.

## Buenas prácticas
- **Cuentas con nombres parecidos:** usa el nombre tal como aparece en el MCC, o pide primero la lista de cuentas.
- **Datos de clientes:** el dashboard contiene información confidencial. Compártelo solo con quien corresponda.
- **Últimos días:** las conversiones de los 1 a 3 días más recientes pueden estar incompletas. Claude lo menciona en las notas.
- **Cuota diaria compartida:** el proyecto tiene **2.880 consultas al día** para todo el equipo. Un informe completo usa entre 10 y 15, así que alcanza de sobra. Aun así, evita pedir informes completos de todas las cuentas a la vez.

## Lo que Claude no puede hacer
- **Modificar nada:** crear o pausar campañas, cambiar presupuestos o pujas, ni agregar palabras negativas. Te da la recomendación para que la apliques en Google Ads.
- **Ver cuentas fuera del MCC GL MENTORING AGENCIA**, ni cuentas a las que tu correo no tiene acceso.
