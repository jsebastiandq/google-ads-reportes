"""Inicio de sesión en Google para el MCP de Google Ads, sin Google Cloud SDK.

Crea las Application Default Credentials (ADC) que usa el servidor `google-ads-mcp`:
el mismo archivo que generaría `gcloud auth application-default login`, sin pedir
permisos de administrador.

Ejecútalo con el Python del entorno de google-ads-mcp. Ese entorno ya incluye
google-auth-oauthlib, porque es una dependencia de la librería google-ads.

    python login_google.py --json client_secret.json      # abre el navegador e inicia sesión
    python login_google.py --verificar                    # solo comprueba la sesión
"""
import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

ADWORDS = "https://www.googleapis.com/auth/adwords"
SCOPES = [ADWORDS, "https://www.googleapis.com/auth/cloud-platform"]


def ruta_adc() -> Path:
    """Misma ruta que busca google.auth.default()."""
    if os.environ.get("CLOUDSDK_CONFIG"):
        base = Path(os.environ["CLOUDSDK_CONFIG"])
    elif os.name == "nt":
        base = Path(os.environ["APPDATA"]) / "gcloud"
    else:
        base = Path.home() / ".config" / "gcloud"
    return base / "application_default_credentials.json"


def fallar(msg: str) -> None:
    print(f"[X] {msg}", file=sys.stderr)
    sys.exit(1)


def iniciar_sesion(ruta_json: str) -> None:
    from google_auth_oauthlib.flow import InstalledAppFlow

    datos = json.loads(Path(ruta_json).read_text(encoding="utf-8"))
    if "installed" not in datos:
        fallar("Ese JSON no es un cliente OAuth de tipo 'App de escritorio'. Pide el correcto al administrador.")

    flow = InstalledAppFlow.from_client_config(datos, scopes=SCOPES)
    creds = flow.run_local_server(
        port=0,
        open_browser=True,
        prompt="consent",
        authorization_prompt_message=(
            "Si el navegador no se abre solo, copia esta dirección en el navegador:\n{url}\n"
        ),
        success_message="Listo. Ya puedes cerrar esta pestaña y volver a la terminal.",
    )
    otorgados = set(getattr(creds, "granted_scopes", None) or creds.scopes or [])
    if otorgados and ADWORDS not in otorgados:
        fallar("No marcaste el permiso de Google Ads. Repite el instalador y marca TODAS las casillas.")
    if not creds.refresh_token:
        fallar("Google no devolvió un token de actualización. Repite el instalador.")

    destino = ruta_adc()
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        respaldo = destino.with_name(f"application_default_credentials.backup-{time.strftime('%Y%m%d-%H%M%S')}.json")
        shutil.copy2(destino, respaldo)
    contenido = {
        "client_id": creds.client_id,
        "client_secret": creds.client_secret,
        "refresh_token": creds.refresh_token,
        "type": "authorized_user",
        "universe_domain": "googleapis.com",
    }
    tmp = destino.with_suffix(".tmp")
    tmp.write_text(json.dumps(contenido, indent=2), encoding="utf-8")
    if os.name != "nt":
        os.chmod(tmp, 0o600)
    os.replace(tmp, destino)
    print(f"[OK] Sesión guardada en {destino}")


def verificar() -> None:
    import google.auth
    from google.auth.transport.requests import Request

    try:
        creds, _ = google.auth.default(scopes=[ADWORDS])
        creds.refresh(Request())
    except Exception as e:  # noqa: BLE001 - se muestra el error al usuario
        fallar(f"La sesión de Google no es válida ({type(e).__name__}: {e}). Repite el instalador con inicio de sesión.")
    print("[OK] Sesión de Google válida")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--json", help="JSON del cliente OAuth de escritorio")
    p.add_argument("--verificar", action="store_true", help="solo comprobar la sesión existente")
    a = p.parse_args()
    if a.verificar:
        verificar()
        return
    if not a.json:
        p.error("falta --json")
    iniciar_sesion(a.json)
    verificar()


if __name__ == "__main__":
    main()
