#!/usr/bin/env python3
"""Renderiza el JSON de un informe de Google Ads como un dashboard HTML autocontenido.

Uso:
    python3 render_dashboard.py informe.json [-o salida.html]

Solo usa la librería estándar (compatible con Python 3.9+). El esquema del JSON
está en references/esquema-informe.md.
"""
import argparse
import html
import json
import math
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
TEMPLATE = ASSETS / "dashboard_template.html"

SIMBOLOS = {"COP": "$", "USD": "US$", "EUR": "€", "MXN": "MX$", "CLP": "CLP$",
            "PEN": "S/", "ARS": "AR$", "GBP": "£", "BRL": "R$"}
SIN_DECIMALES = {"COP", "CLP", "JPY", "KRW", "PYG", "ARS"}
MAX_SERIES = {"linea": 4, "barras": 3}


def esc(valor):
    return html.escape("" if valor is None else str(valor), quote=True)


def _miles(numero, decimales):
    """Formato es-CO: punto de miles, coma decimal."""
    texto = f"{abs(numero):,.{decimales}f}"
    texto = texto.replace(",", " ").replace(".", ",").replace(" ", ".")
    return ("-" if numero < 0 else "") + texto


class Formateador:
    def __init__(self, moneda):
        self.moneda = (moneda or "").upper()
        self.simbolo = SIMBOLOS.get(self.moneda, self.moneda + " ")
        self.dec_moneda = 0 if self.moneda in SIN_DECIMALES else 2

    def __call__(self, valor, formato, corto=False):
        if valor is None or valor == "":
            return "—"
        if formato == "texto" or not isinstance(valor, (int, float)):
            return str(valor)
        if isinstance(valor, float) and (math.isnan(valor) or math.isinf(valor)):
            return "—"
        if corto and formato in ("moneda", "entero", "decimal") and abs(valor) >= 1000:
            return self._corto(valor, formato)
        if formato == "moneda":
            return f"{self.simbolo.strip()}\u00a0{_miles(valor, self.dec_moneda)}"
        if formato == "entero":
            return _miles(round(valor), 0)
        if formato == "decimal":
            return _miles(valor, 0 if float(valor).is_integer() else 2)
        if formato == "porcentaje":
            return _miles(valor * 100, 1 if abs(valor) < 10 else 0) + " %"
        if formato == "multiplicador":
            return _miles(valor, 2) + "x"
        return str(valor)

    def _corto(self, valor, formato):
        for limite, sufijo in ((1e9, " mil M"), (1e6, " M"), (1e3, " k")):
            if abs(valor) >= limite:
                num = _miles(valor / limite, 1).rstrip("0").rstrip(",")
                prefijo = self.simbolo.strip() + "\u00a0" if formato == "moneda" else ""
                return f"{prefijo}{num}{sufijo.replace(' ', chr(160))}"
        return str(valor)


def numero_bonito(maximo):
    """Devuelve un máximo de eje 'redondo' y el paso de las 4 líneas de grilla."""
    if maximo <= 0:
        return 1, 0.25
    bruto = maximo / 4
    magnitud = 10 ** math.floor(math.log10(bruto))
    for m in (1, 2, 2.5, 5, 10):
        if bruto <= m * magnitud:
            paso = m * magnitud
            break
    return paso * 4, paso


def delta_html(kpi):
    actual, anterior = kpi.get("valor"), kpi.get("anterior")
    if anterior is None or actual is None:
        return ""
    if anterior == 0:
        texto, cambio = ("nuevo" if actual else "—"), 0
    else:
        cambio = (actual - anterior) / abs(anterior)
        texto = _miles(abs(cambio) * 100, 1) + " %"
    mejor = kpi.get("mejor_si", "mayor")
    if cambio == 0 or mejor == "neutro":
        clase = "neutro"
    else:
        bueno = (cambio > 0) == (mejor == "mayor")
        clase = "bueno" if bueno else "malo"
    flecha = "▲" if cambio > 0 else ("▼" if cambio < 0 else "■")
    estado = {"bueno": "mejora", "malo": "empeora", "neutro": "variación"}[clase]
    return (f'<p class="delta {clase}"><span aria-hidden="true">{flecha}</span> {esc(texto)} '
            f'<span class="sr-only">({estado})</span><span class="delta-ref">vs. periodo anterior</span></p>')


def render_kpis(kpis, fmt):
    tarjetas = []
    for k in kpis:
        tarjetas.append(
            '<article class="kpi">'
            f'<h3>{esc(k.get("etiqueta"))}</h3>'
            f'<p class="kpi-valor">{esc(fmt(k.get("valor"), k.get("formato", "decimal")))}</p>'
            f'{delta_html(k)}'
            + (f'<p class="kpi-ant">Antes: {esc(fmt(k.get("anterior"), k.get("formato", "decimal")))}</p>'
               if k.get("anterior") is not None else "")
            + '</article>')
    return f'<section class="kpis" aria-label="Indicadores clave">{"".join(tarjetas)}</section>'


def tabla_de_datos(grafico, fmt, idx):
    formato = grafico.get("formato", "decimal")
    series = grafico["series"]
    cab = "".join(f'<th scope="col">{esc(s.get("nombre"))}</th>' for s in series)
    filas = []
    for i, cat in enumerate(grafico["categorias"]):
        celdas = "".join(f'<td>{esc(fmt(s["valores"][i] if i < len(s["valores"]) else None, formato))}</td>'
                         for s in series)
        filas.append(f'<tr><th scope="row">{esc(cat)}</th>{celdas}</tr>')
    return ('<details class="ver-datos"><summary>Ver datos</summary>'
            f'<div class="tabla-scroll" role="region" tabindex="0" aria-label="Datos de {esc(grafico.get("titulo"))}">'
            f'<table class="datos"><thead><tr><th scope="col">{esc(grafico.get("eje_x", "Categoría"))}</th>{cab}</tr></thead>'
            f'<tbody>{"".join(filas)}</tbody></table></div></details>')


def leyenda(series, tipo):
    if len(series) < 2:
        return ""
    marca = "linea" if tipo == "linea" else "caja"
    items = "".join(f'<li><span class="clave {marca} s{i + 1}" aria-hidden="true"></span>{esc(s.get("nombre"))}</li>'
                    for i, s in enumerate(series))
    return f'<ul class="leyenda">{items}</ul>'


def grafico_linea(g, fmt, idx):
    W, H, izq, der, sup, inf = 560, 230, 64, 12, 12, 30
    ancho, alto = W - izq - der, H - sup - inf
    cats, series = g["categorias"], g["series"]
    formato = g.get("formato", "decimal")
    n = len(cats)
    maximo = max([v for s in series for v in s["valores"] if isinstance(v, (int, float))] or [0])
    tope, paso = numero_bonito(maximo)

    def x(i):
        return izq + (ancho * i / (n - 1) if n > 1 else ancho / 2)

    def y(v):
        return sup + alto - (v / tope) * alto

    partes = []
    for k in range(5):
        val = paso * k
        yy = y(val)
        partes.append(f'<line class="grid" x1="{izq}" x2="{W - der}" y1="{yy:.1f}" y2="{yy:.1f}"/>')
        partes.append(f'<text class="eje" x="{izq - 8}" y="{yy + 4:.1f}" text-anchor="end">{esc(fmt(val, formato, corto=True))}</text>')
    marcas = sorted({0, n - 1} | {round(i * (n - 1) / 3) for i in range(4)}) if n > 1 else [0]
    for i in marcas:
        anchor = "start" if i == 0 else ("end" if i == n - 1 else "middle")
        partes.append(f'<text class="eje" x="{x(i):.1f}" y="{H - 8}" text-anchor="{anchor}">{esc(cats[i])}</text>')
    for si, s in enumerate(series):
        pts, tramo = [], []
        for i, v in enumerate(s["valores"]):
            if isinstance(v, (int, float)):
                tramo.append(f"{x(i):.1f},{y(v):.1f}")
            elif tramo:
                pts.append(tramo)
                tramo = []
        if tramo:
            pts.append(tramo)
        for t in pts:
            partes.append(f'<polyline class="serie s{si + 1}" points="{" ".join(t)}"/>')
        ultimo = next((i for i in range(len(s["valores"]) - 1, -1, -1) if isinstance(s["valores"][i], (int, float))), None)
        if ultimo is not None:
            partes.append(f'<circle class="punto s{si + 1}" cx="{x(ultimo):.1f}" cy="{y(s["valores"][ultimo]):.1f}" r="4"/>')
    partes.append(f'<line class="cruz" x1="0" x2="0" y1="{sup}" y2="{sup + alto}" hidden/>')
    datos = {"tipo": "linea", "x0": izq, "ancho": ancho, "n": n, "categorias": cats,
             "series": [{"nombre": s.get("nombre"), "texto": [fmt(v, formato) for v in s["valores"]]} for s in series]}
    return svg_envoltura(g, idx, W, H, "".join(partes), datos, fmt)


def grafico_barras(g, fmt, idx):
    cats, series = g["categorias"], g["series"]
    formato = g.get("formato", "decimal")
    n, ns = len(cats), len(series)
    W, izq, der, sup = 560, 150, 76, 8
    alto_barra, hueco = 18, 2
    alto_grupo = ns * alto_barra + (ns - 1) * hueco + 14
    H = sup + n * alto_grupo + 8
    ancho = W - izq - der
    maximo = max([v for s in series for v in s["valores"] if isinstance(v, (int, float))] or [0]) or 1
    partes = [f'<line class="base" x1="{izq}" x2="{izq}" y1="{sup}" y2="{H - 8}"/>']
    for i, cat in enumerate(cats):
        y0 = sup + i * alto_grupo + 7
        etiqueta = cat if len(str(cat)) <= 20 else str(cat)[:19] + "…"
        partes.append(f'<text class="eje cat" x="{izq - 8}" y="{y0 + (alto_grupo - 14) / 2 + 4:.1f}" text-anchor="end">'
                      f'<title>{esc(cat)}</title>{esc(etiqueta)}</text>')
        for si, s in enumerate(series):
            v = s["valores"][i] if i < len(s["valores"]) else None
            yb = y0 + si * (alto_barra + hueco)
            largo = (v / maximo) * ancho if isinstance(v, (int, float)) and v > 0 else 0
            ancho_redondeo = min(4, largo / 2)
            if largo > 0:
                partes.append(
                    f'<path class="barra s{si + 1}" d="M{izq},{yb} h{largo - ancho_redondeo:.1f} '
                    f'a{ancho_redondeo:.1f},{ancho_redondeo:.1f} 0 0 1 {ancho_redondeo:.1f},{ancho_redondeo:.1f} '
                    f'v{alto_barra - 2 * ancho_redondeo:.1f} '
                    f'a{ancho_redondeo:.1f},{ancho_redondeo:.1f} 0 0 1 -{ancho_redondeo:.1f},{ancho_redondeo:.1f} '
                    f'h-{largo - ancho_redondeo:.1f} z"/>')
            partes.append(f'<text class="valor" x="{izq + largo + 6:.1f}" y="{yb + alto_barra / 2 + 4:.1f}">'
                          f'{esc(fmt(v, formato, corto=True))}</text>')
        partes.append(f'<rect class="hit" data-i="{i}" x="0" y="{y0 - 7}" width="{W}" height="{alto_grupo}" tabindex="-1"/>')
    datos = {"tipo": "barras", "n": n, "categorias": cats,
             "series": [{"nombre": s.get("nombre"), "texto": [fmt(v, formato) for v in s["valores"]]} for s in series]}
    return svg_envoltura(g, idx, W, H, "".join(partes), datos, fmt)


def svg_envoltura(g, idx, W, H, contenido, datos, fmt):
    titulo = esc(g.get("titulo"))
    datos_json = json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")
    return (f'<figure class="grafico" data-grafico="{idx}">'
            f'<figcaption id="g{idx}-t">{titulo}</figcaption>'
            f'{leyenda(g["series"], g.get("tipo"))}'
            f'<div class="lienzo">'
            f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="g{idx}-t" tabindex="0" '
            f'aria-description="Usa las flechas para recorrer los valores; la tabla completa está en Ver datos.">'
            f'{contenido}</svg>'
            f'<div class="tooltip" role="status" hidden></div></div>'
            f'<script type="application/json" id="g{idx}-datos">{datos_json}</script>'
            f'{tabla_de_datos(g, fmt, idx)}</figure>')


def render_graficos(graficos, fmt):
    piezas = []
    for idx, g in enumerate(graficos):
        tipo = g.get("tipo", "linea")
        limite = MAX_SERIES.get(tipo, 4)
        if len(g.get("series", [])) > limite:
            print(f"Aviso: '{g.get('titulo')}' tiene más de {limite} series; se muestran las primeras {limite}.",
                  file=sys.stderr)
            g["series"] = g["series"][:limite]
        if not g.get("categorias") or not g.get("series"):
            continue
        piezas.append(grafico_barras(g, fmt, idx) if tipo == "barras" else grafico_linea(g, fmt, idx))
    if not piezas:
        return ""
    return f'<section class="graficos" aria-label="Gráficos">{"".join(piezas)}</section>'


def render_hallazgos(hallazgos):
    if not hallazgos:
        return ""
    iconos = {"alta": "●", "media": "◆", "baja": "○"}
    orden = {"alta": 0, "media": 1, "baja": 2}
    items = []
    for h in sorted(hallazgos, key=lambda h: orden.get(h.get("prioridad", "media"), 1)):
        p = h.get("prioridad", "media")
        p = p if p in orden else "media"
        accion = f'<p class="accion"><strong>Acción:</strong> {esc(h.get("accion"))}</p>' if h.get("accion") else ""
        items.append(f'<li class="hallazgo p-{p}"><p class="prioridad"><span aria-hidden="true">{iconos[p]}</span> '
                     f'Prioridad {esc(p)}</p><h3>{esc(h.get("titulo"))}</h3>'
                     f'<p>{esc(h.get("detalle"))}</p>{accion}</li>')
    return f'<section aria-labelledby="h-hallazgos"><h2 id="h-hallazgos">Hallazgos y recomendaciones</h2><ol class="hallazgos">{"".join(items)}</ol></section>'


def render_tablas(tablas, fmt):
    piezas = []
    for t_idx, t in enumerate(tablas):
        cols = t.get("columnas", [])
        if not cols:
            continue
        tid = f"t{t_idx}"
        cab = []
        for c in cols:
            tipo = "texto" if c.get("formato", "texto") == "texto" else "numero"
            cab.append(f'<th scope="col" data-type="{tipo}"><button type="button" commandfor="{tid}" command="--sort" '
                       f'aria-description="Ordenable">{esc(c.get("etiqueta"))}'
                       f'<svg class="icono-orden" aria-hidden="true" viewBox="0 0 10 14"><path class="arriba" d="M5 1 9 6H1z"/><path class="abajo" d="M5 13 1 8h8z"/></svg>'
                       f'</button></th>')
        filas = []
        for fila in t.get("filas", []):
            celdas = []
            for ci, c in enumerate(cols):
                v = fila.get(c.get("clave"))
                f = c.get("formato", "texto")
                dv = f' data-value="{esc(v)}"' if isinstance(v, (int, float)) else ""
                clase = ' class="num"' if f != "texto" else ""
                if ci == 0:
                    celdas.append(f'<th scope="row"{dv}>{esc(fmt(v, f))}</th>')
                else:
                    celdas.append(f'<td{clase}{dv}>{esc(fmt(v, f))}</td>')
            filas.append(f'<tr>{"".join(celdas)}</tr>')
        desc = f'<p class="tabla-desc">{esc(t.get("descripcion"))}</p>' if t.get("descripcion") else ""
        piezas.append(
            f'<section class="bloque-tabla">'
            f'<div class="tabla-scroll" role="region" tabindex="0" aria-labelledby="{tid}-cap">'
            f'<table id="{tid}" class="ordenable"><caption id="{tid}-cap">{esc(t.get("titulo"))}{desc}</caption>'
            f'<thead><tr>{"".join(cab)}</tr></thead><tbody>{"".join(filas)}</tbody></table></div></section>')
    if not piezas:
        return ""
    return f'<section aria-labelledby="h-detalle"><h2 id="h-detalle">Detalle</h2>{"".join(piezas)}</section>'


def render(informe):
    cuenta = informe.get("cuenta", {})
    periodo = informe.get("periodo", {})
    fmt = Formateador(cuenta.get("moneda"))
    comp = ""
    if periodo.get("comparacion_inicio"):
        comp = f' · comparado con {esc(periodo.get("comparacion_inicio"))} a {esc(periodo.get("comparacion_fin"))}'
    meta = (f'{esc(cuenta.get("nombre"))} ({esc(cuenta.get("id"))}) · {esc(periodo.get("inicio"))} a '
            f'{esc(periodo.get("fin"))}{comp} · {esc(cuenta.get("moneda"))} · {esc(cuenta.get("zona_horaria"))}')
    resumen = f'<p class="resumen">{esc(informe.get("resumen"))}</p>' if informe.get("resumen") else ""
    notas = ""
    if informe.get("notas"):
        notas = '<aside class="notas"><h2>Notas</h2><ul>' + "".join(f"<li>{esc(n)}</li>" for n in informe["notas"]) + "</ul></aside>"
    cuerpo = (f'<header class="cabecera"><h1>{esc(informe.get("titulo", "Informe Google Ads"))}</h1>'
              f'<p class="meta">{meta}</p>{resumen}</header>'
              f'<main>{render_kpis(informe.get("kpis", []), fmt)}'
              f'{render_hallazgos(informe.get("hallazgos", []))}'
              f'{render_graficos(informe.get("graficos", []), fmt)}'
              f'{render_tablas(informe.get("tablas", []), fmt)}{notas}</main>'
              f'<footer>Generado el {esc(informe.get("generado"))} con datos de la API de Google Ads (solo lectura).</footer>'
              '<p id="estado-orden" class="sr-only" role="status"></p>')
    plantilla = TEMPLATE.read_text(encoding="utf-8")
    return (plantilla.replace("{{TITULO}}", esc(informe.get("titulo", "Informe Google Ads")))
            .replace("{{CUERPO}}", cuerpo))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("informe", type=Path, help="JSON del informe")
    ap.add_argument("-o", "--salida", type=Path, help="HTML de salida (por defecto, junto al JSON)")
    args = ap.parse_args()
    try:
        informe = json.loads(args.informe.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"No se pudo leer {args.informe}: {e}")
    salida = args.salida or args.informe.with_suffix(".html")
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(render(informe), encoding="utf-8")
    print(salida.resolve())


if __name__ == "__main__":
    main()
