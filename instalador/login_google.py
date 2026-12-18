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


class _Receptor:
    """App WSGI que guarda la redirección de Google (la que trae code= o error=).

    Ignora cualquier otra petición: conexiones de prueba del navegador o del antivirus,
    /favicon.ico, etc. Por eso no usamos flow.run_local_server(), que atiende una sola
    petición y falla con WSGITimeoutError si la primera no es la de Google.
    """

    def __init__(self) -> None:
        self.uri = None

    def __call__(self, environ, start_response):
        import wsgiref.util

        consulta = environ.get("QUERY_STRING", "")
        if self.uri is None and ("code=" in consulta or "error=" in consulta):
            self.uri = wsgiref.util.request_uri(environ)
            texto = "Listo. Ya puedes cerrar esta pesta\u00f1a y volver a la terminal."
        else:
            texto = "Esperando la respuesta de Google..."
        start_response("200 OK", [("Content-Type", "text/html; charset=utf-8")])
        return [f"<!doctype html><meta charset=utf-8><p style='font:16px sans-serif'>{texto}</p>".encode("utf-8")]


def esperar_redireccion(server, receptor: _Receptor, limite_s: int = 900):
    """Atiende peticiones hasta recibir la de Google o agotar el tiempo."""
    server.timeout = 1
    fin = time.monotonic() + limite_s
    while receptor.uri is None and time.monotonic() < fin:
        server.handle_request()
    return receptor.uri


def crear_servidor(receptor: _Receptor):
    import wsgiref.simple_server

    class _Silencioso(wsgiref.simple_server.WSGIRequestHandler):
        def log_message(self, *args):  # sin registro de peticiones en la terminal
            pass

    return wsgiref.simple_server.make_server("localhost", 0, receptor, handler_class=_Silencioso)


def iniciar_sesion(ruta_json: str) -> None:
    import webbrowser

    from google_auth_oauthlib.flow import InstalledAppFlow

    datos = json.loads(Path(ruta_json).read_text(encoding="utf-8"))
    if "installed" not in datos:
        fallar("Ese JSON no es un cliente OAuth de tipo 'App de escritorio'. Pide el correcto al administrador.")

    # Si la persona desmarca una casilla, oauthlib lanzaria "Scope has changed"; preferimos el mensaje propio de abajo.
    os.environ.setdefault("OAUTHLIB_RELAX_TOKEN_SCOPE", "1")
    flow = InstalledAppFlow.from_client_config(datos, scopes=SCOPES)
    receptor = _Receptor()
    server = crear_servidor(receptor)
    try:
        flow.redirect_uri = f"http://localhost:{server.server_port}/"
        url, _ = flow.authorization_url(prompt="consent")
        print("Se abrira el navegador. Si no se abre solo, copia esta direccion en el navegador:\n")
        print(url + "\n")
        print("Esperando a que termines el inicio de sesion en el navegador (hasta 15 minutos)...")
        webbrowser.open(url, new=1, autoraise=True)
        uri = esperar_redireccion(server, receptor)
    finally:
        server.server_close()

    if uri is None:
        fallar("Se agoto el tiempo esperando el inicio de sesion. Repite el instalador.")
    if "error=" in uri.split("?", 1)[-1] and "code=" not in uri:
        fallar("Google no autorizo el acceso (cancelaste o falto un permiso). Repite el instalador y marca TODAS las casillas.")
    # oauthlib exige https en la URL de respuesta; la redireccion a localhost es http.
    try:
        flow.fetch_token(authorization_response=uri.replace("http://", "https://", 1))
    except Exception as e:  # noqa: BLE001 - se muestra el error al usuario
        fallar(f"Google rechazo el inicio de sesion ({type(e).__name__}: {e}). Repite el instalador.")
    creds = flow.credentials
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
