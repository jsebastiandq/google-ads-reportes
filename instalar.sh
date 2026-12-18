#!/usr/bin/env bash
# Instalador del MCP de Google Ads para cada persona del equipo (macOS).
#
# Uso interactivo:      bash instalar.sh
# Uso con argumentos:   bash instalar.sh --proyecto gl-mentoring --mcc 4979448239 --json ~/Downloads/client_secret_xxx.json
# Opciones:             --sin-login   repite la configuración sin volver a iniciar sesión en Google
#
# Qué hace:
#   1. Instala pipx, Python 3.12 y Google Cloud SDK con Homebrew (si faltan).
#   2. Instala el servidor google-ads-mcp (versión fija) y su configuración de SOLO LECTURA.
#   3. Guarda GOOGLE_CLOUD_PROJECT y GOOGLE_ADS_LOGIN_CUSTOMER_ID en ~/.zshrc (para Claude Code).
#   4. Inicia sesión en Google (abre el navegador) con los permisos de Google Ads.
#   5. Agrega el MCP a Claude Desktop y verifica todo.
set -euo pipefail

VERSION_MCP="0.0.7"
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIR_MCP="$HOME/.google-ads-mcp"
PROYECTO="" MCC="" JSON="" SIN_LOGIN=0
SCOPES="https://www.googleapis.com/auth/adwords,https://www.googleapis.com/auth/cloud-platform"
ZSHRC="$HOME/.zshrc"
INICIO_BLOQUE="# >>> google-ads-reportes >>>"
FIN_BLOQUE="# <<< google-ads-reportes <<<"

paso() { printf '\n\033[1m== %s\033[0m\n' "$1"; }
error() { printf '\033[31m✖ %s\033[0m\n' "$1" >&2; exit 1; }
ok() { printf '✅ %s\n' "$1"; }

while [ $# -gt 0 ]; do
  case "$1" in
    --proyecto) PROYECTO="${2:-}"; shift 2 ;;
    --mcc) MCC="${2:-}"; shift 2 ;;
    --json) JSON="${2:-}"; shift 2 ;;
    --sin-login) SIN_LOGIN=1; shift ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    *) error "Opción desconocida: $1 (usa --help)" ;;
  esac
done

preguntar() { # $1 = nombre de variable, $2 = texto
  local actual="${!1}"
  if [ -z "$actual" ]; then
    [ -t 0 ] || error "Falta $2. Pásalo como argumento (ver --help)."
    read -r -p "$2: " actual
    printf -v "$1" '%s' "$actual"
  fi
}

[ "$(uname)" = "Darwin" ] || error "Este instalador es para macOS. En Windows usa instalar.ps1."

paso "Datos que te dio el administrador"
preguntar PROYECTO "ID del proyecto de Google Cloud"
preguntar MCC "ID del MCC de Google Ads (10 dígitos)"
MCC="${MCC//-/}"; MCC="${MCC// /}"
[[ "$MCC" =~ ^[0-9]{10}$ ]] || error "El ID del MCC debe tener 10 dígitos (recibido: '$MCC')."
if [ "$SIN_LOGIN" -eq 0 ]; then
  preguntar JSON "Ruta del archivo JSON del cliente OAuth (puedes arrastrarlo aquí)"
  JSON="${JSON%\"}"; JSON="${JSON#\"}"; JSON="${JSON%\'}"; JSON="${JSON#\'}"; JSON="${JSON% }"
  JSON="${JSON/#\~/$HOME}"
  [ -f "$JSON" ] || error "No encuentro el archivo: $JSON"
  grep -q '"installed"' "$JSON" || error "Ese JSON no es un cliente OAuth de tipo 'App de escritorio'. Pide el correcto al administrador."
fi
ok "Proyecto: $PROYECTO · MCC: $MCC"

paso "1/5 Herramientas (Homebrew)"
if ! command -v brew >/dev/null 2>&1; then
  for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do
    [ -x "$b" ] && eval "$("$b" shellenv)" && break
  done
fi
command -v brew >/dev/null 2>&1 || error "Falta Homebrew. Instálalo desde https://brew.sh y vuelve a ejecutar este script."
command -v pipx >/dev/null 2>&1 || brew install pipx
command -v python3.12 >/dev/null 2>&1 || brew install python@3.12
command -v gcloud >/dev/null 2>&1 || brew install --cask google-cloud-sdk
pipx ensurepath >/dev/null 2>&1 || true
export PATH="$HOME/.local/bin:$PATH"
PY="$(command -v python3.12)"
ok "pipx, Python 3.12 y gcloud listos"

paso "2/5 Servidor MCP de Google Ads $VERSION_MCP (solo lectura)"
if ! pipx list --short 2>/dev/null | grep -q "^google-ads-mcp $VERSION_MCP"; then
  pipx install --force --python "$PY" "google-ads-mcp==$VERSION_MCP" >/dev/null
fi
EXE="$(pipx environment --value PIPX_BIN_DIR)/google-ads-mcp"
[ -x "$EXE" ] || error "No se encontró el ejecutable google-ads-mcp después de instalarlo."
mkdir -p "$DIR_MCP"
cp "$RAIZ/config/tools_config.yaml" "$DIR_MCP/tools_config.yaml"
ok "Servidor: $EXE"
ok "Configuración de solo lectura: $DIR_MCP/tools_config.yaml"

paso "3/5 Variables de entorno en ~/.zshrc (Claude Code)"
touch "$ZSHRC"
if grep -qF "$INICIO_BLOQUE" "$ZSHRC"; then
  awk -v ini="$INICIO_BLOQUE" -v fin="$FIN_BLOQUE" '
    $0 == ini {salta=1; next} $0 == fin {salta=0; next} !salta' "$ZSHRC" > "$ZSHRC.tmp" && mv "$ZSHRC.tmp" "$ZSHRC"
fi
cat >> "$ZSHRC" <<EOF
$INICIO_BLOQUE
export GOOGLE_CLOUD_PROJECT="$PROYECTO"
export GOOGLE_ADS_LOGIN_CUSTOMER_ID="$MCC"
$FIN_BLOQUE
EOF
export GOOGLE_CLOUD_PROJECT="$PROYECTO" GOOGLE_ADS_LOGIN_CUSTOMER_ID="$MCC"
ok "Guardadas en $ZSHRC"

if [ "$SIN_LOGIN" -eq 0 ]; then
  paso "4/5 Inicio de sesión con tu cuenta de Google"
  echo "Se abrirá el navegador. Entra con la cuenta que tiene acceso al MCC de Google Ads."
  echo "Si aparece 'Google no ha verificado esta app': Configuración avanzada → Ir a … (no seguro)."
  echo "Marca TODAS las casillas de permisos."
  gcloud auth application-default login --scopes="$SCOPES" --client-id-file="$JSON"
else
  paso "4/5 Inicio de sesión omitido (--sin-login)"
fi

paso "5/5 Claude Desktop y verificación"
"$PY" "$RAIZ/instalador/configurar_claude_desktop.py" \
  --exe "$EXE" --tools-config "$DIR_MCP/tools_config.yaml" --proyecto "$PROYECTO" --mcc "$MCC"
set +e
bash "$RAIZ/skills/google-ads-reportes/scripts/check_setup.sh"
resultado=$?
set -e

echo
if [ "$resultado" -eq 0 ]; then
  echo "🎉 Listo."
  echo "   • Claude Desktop: ciérralo por completo (Cmd+Q) y ábrelo de nuevo. En el chat, el icono de"
  echo "     herramientas debe mostrar 'google-ads'."
  echo "   • Claude Code: abre una terminal NUEVA y ejecuta 'claude'."
  echo "   Prueba: \"Lista las cuentas de Google Ads del MCC\""
else
  echo "Revisa los puntos marcados con ❌ arriba. Puedes repetir: bash instalar.sh --sin-login --proyecto $PROYECTO --mcc $MCC"
fi
