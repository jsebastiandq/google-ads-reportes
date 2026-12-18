#!/usr/bin/env python3
"""Agrega (o actualiza) el servidor MCP "google-ads" en la configuración de Claude Desktop.

Funciona en macOS y Windows. Conserva los demás servidores y opciones del archivo
y guarda una copia de respaldo antes de modificarlo.

Uso:
  python3 configurar_claude_desktop.py --exe RUTA_google-ads-mcp --tools-config RUTA_tools_config.yaml \
      --proyecto ID_PROYECTO --mcc 1234567890
"""
import argparse
import json
import os
import platform
import shutil
import sys
import time
from pathlib import Path

NOMBRE_SERVIDOR = "google-ads"


def rutas_config():
    """Posibles ubicaciones de claude_desktop_config.json, en orden de preferencia."""
    sistema = platform.system()
    if sistema == "Darwin":
        return [Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"]
    if sistema == "Windows":
        # Según la versión, Claude guarda sus datos en %APPDATA%\\Claude o en %LOCALAPPDATA%\\Claude.
        # En la versión de Microsoft Store (MSIX) esas carpetas se virtualizan dentro del paquete:
        # Packages\\Claude_*\\LocalCache\\{Roaming,Local}\\Claude. Se ha visto una versión que lee y
        # escribe sus logs en LocalCache\\Local\\Claude, no en Roaming.
        rutas = []
        appdata = os.environ.get("APPDATA")
        local = os.environ.get("LOCALAPPDATA")
        if local:
            paquetes = Path(local) / "Packages"
            if paquetes.is_dir():
                for p in sorted(paquetes.glob("Claude_*")):
                    for sub in ("Local", "Roaming"):
                        rutas.append(p / "LocalCache" / sub / "Claude" / "claude_desktop_config.json")
            # Versiones recientes: %LOCALAPPDATA%\\Claude-Data\\claude_<id>\\ (es la que muestra
            # Configuración → Aplicación de escritorio → Editar configuración).
            datos = Path(local) / "Claude-Data"
            if datos.is_dir():
                for d in sorted(datos.iterdir()):
                    if d.is_dir():
                        rutas.append(d / "claude_desktop_config.json")
            rutas.append(Path(local) / "Claude" / "claude_desktop_config.json")
        if appdata:
            rutas.append(Path(appdata) / "Claude" / "claude_desktop_config.json")
        return rutas
    return [Path.home() / ".config" / "Claude" / "claude_desktop_config.json"]


def elegir_rutas():
    """Todas las ubicaciones donde Claude Desktop puede leer su configuración.

    En Windows hay dos: %APPDATA%\\Claude (instalador normal y versiones recientes de la
    Store) y la carpeta privada del paquete MSIX. No hay forma fiable de saber cuál lee
    la app instalada, así que se escribe en todas las que tengan carpeta, y siempre en
    %APPDATA%\\Claude.
    """
    rutas = rutas_config()
    if not rutas:
        sys.exit("No se pudo determinar la carpeta de configuración de Claude Desktop.")
    elegidas = [r for r in rutas[:-1] if r.exists() or r.parent.is_dir()]
    elegidas.append(rutas[-1])
    return elegidas


def escribir(destino: Path, entrada: dict) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    config = {}
    if destino.exists() and destino.stat().st_size > 0:
        try:
            config = json.loads(destino.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            sys.exit(f"El archivo {destino} no es JSON válido ({e}). Corrígelo o renómbralo y vuelve a intentar.")
        respaldo = destino.with_name(f"claude_desktop_config.backup-{time.strftime('%Y%m%d-%H%M%S')}.json")
        shutil.copy2(destino, respaldo)
        print(f"Respaldo: {respaldo}")
    config.setdefault("mcpServers", {})[NOMBRE_SERVIDOR] = entrada
    tmp = destino.with_suffix(".tmp")
    tmp.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, destino)
    print(f"Claude Desktop configurado: {destino}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--exe", required=True, help="Ruta absoluta del ejecutable google-ads-mcp")
    ap.add_argument("--tools-config", required=True, help="Ruta absoluta de tools_config.yaml (solo lectura)")
    ap.add_argument("--proyecto", required=True, help="ID del proyecto de Google Cloud")
    ap.add_argument("--mcc", required=True, help="ID del MCC (10 dígitos)")
    ap.add_argument("--ruta", action="append", help="Ruta exacta de claude_desktop_config.json (la que abre Configuración → Aplicación de escritorio → Editar configuración). Se puede repetir. Si se indica, solo se escribe ahí.")
    args = ap.parse_args()

    for etiqueta, ruta in (("ejecutable", args.exe), ("tools_config", args.tools_config)):
        if not Path(ruta).is_file():
            sys.exit(f"No existe el {etiqueta}: {ruta}")

    entrada = {
        "command": str(Path(args.exe).resolve()),
        "args": [],
        "env": {
            "GOOGLE_CLOUD_PROJECT": args.proyecto,
            "GOOGLE_ADS_LOGIN_CUSTOMER_ID": args.mcc.replace("-", "").strip(),
            "GOOGLE_ADS_MCP_TOOLS_CONFIG": str(Path(args.tools_config).resolve()),
        },
    }
    if args.ruta:
        destinos = []
        for r in args.ruta:
            d = Path(r.strip().strip('"').strip("'"))
            if d.is_dir() or d.suffix.lower() != ".json":  # se aceptó una carpeta
                d = d / "claude_desktop_config.json"
            destinos.append(d)
    else:
        destinos = elegir_rutas()
    for destino in destinos:
        escribir(destino, entrada)


if __name__ == "__main__":
    main()
