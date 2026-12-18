#!/usr/bin/env bash
# Verifica los requisitos del MCP de Google Ads (macOS) y dice qué falta.
# Uso: bash check_setup.sh
set -u

VERSION_MCP="0.0.7"
OK="✅"; NO="❌"
fallos=0
falla() { echo "$NO $1"; echo "   → $2"; fallos=$((fallos + 1)); }
bien() { echo "$OK $1"; }
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

echo "== Requisitos del MCP de Google Ads =="

# 1. Herramientas
if command -v pipx >/dev/null 2>&1; then bien "pipx $(pipx --version 2>/dev/null)"
else falla "pipx no está instalado" "brew install pipx && pipx ensurepath  (y reinicia la terminal)"; fi
if command -v python3.12 >/dev/null 2>&1; then bien "python3.12 ($(command -v python3.12))"
else falla "python3.12 no está instalado" "brew install python@3.12"; fi
if command -v gcloud >/dev/null 2>&1; then bien "gcloud $(gcloud --version 2>/dev/null | head -1 | awk '{print $NF}')"
else falla "gcloud no está instalado" "brew install --cask google-cloud-sdk  (y reinicia la terminal)"; fi

# 2. Servidor instalado
EXE="$HOME/.local/bin/google-ads-mcp"
if [ -x "$EXE" ] && pipx list --short 2>/dev/null | grep -q "^google-ads-mcp $VERSION_MCP"; then
  bien "google-ads-mcp $VERSION_MCP instalado ($EXE)"
else
  falla "google-ads-mcp $VERSION_MCP no está instalado" "Ejecuta instalar.sh de nuevo (con --sin-login si ya iniciaste sesión)"
fi
if [ -f "$HOME/.google-ads-mcp/tools_config.yaml" ]; then bien "Configuración de solo lectura en ~/.google-ads-mcp/"
else falla "Falta ~/.google-ads-mcp/tools_config.yaml" "Ejecuta instalar.sh de nuevo"; fi

# 3. Credenciales
ADC="${GOOGLE_APPLICATION_CREDENTIALS:-$HOME/.config/gcloud/application_default_credentials.json}"
LOGIN="gcloud auth application-default login --scopes=https://www.googleapis.com/auth/adwords,https://www.googleapis.com/auth/cloud-platform --client-id-file=<ruta/client_secret.json>"
if [ -f "$ADC" ]; then
  if command -v gcloud >/dev/null 2>&1 && gcloud auth application-default print-access-token >/dev/null 2>&1; then
    bien "Sesión de Google válida ($ADC)"
  else
    falla "La sesión de Google expiró o fue revocada" "$LOGIN"
  fi
else
  falla "No has iniciado sesión en Google" "$LOGIN"
fi

# 4. Variables (Claude Code)
if [ -n "${GOOGLE_CLOUD_PROJECT:-}" ]; then bien "GOOGLE_CLOUD_PROJECT=$GOOGLE_CLOUD_PROJECT"
else falla "GOOGLE_CLOUD_PROJECT no está definida en esta terminal" "Abre una terminal nueva o ejecuta instalar.sh"; fi
if [ -n "${GOOGLE_ADS_LOGIN_CUSTOMER_ID:-}" ]; then
  limpio="${GOOGLE_ADS_LOGIN_CUSTOMER_ID//-/}"
  if [[ "$limpio" =~ ^[0-9]{10}$ ]]; then bien "GOOGLE_ADS_LOGIN_CUSTOMER_ID=$limpio (MCC)"
  else falla "GOOGLE_ADS_LOGIN_CUSTOMER_ID no tiene 10 dígitos" "Usa el ID del MCC sin guiones"; fi
else
  falla "GOOGLE_ADS_LOGIN_CUSTOMER_ID no está definida en esta terminal" "Abre una terminal nueva o ejecuta instalar.sh"
fi

# 5. Claude Desktop
CFG="$HOME/Library/Application Support/Claude/claude_desktop_config.json"
if [ -f "$CFG" ] && python3 -c "import json,sys; sys.exit(0 if 'google-ads' in json.load(open(sys.argv[1])).get('mcpServers',{}) else 1)" "$CFG" 2>/dev/null; then
  bien "Claude Desktop tiene el MCP 'google-ads'"
else
  echo "ℹ️  Claude Desktop no tiene el MCP 'google-ads' (solo importa si usas Claude Desktop) → ejecuta instalar.sh"
fi

echo
if [ "$fallos" -eq 0 ]; then echo "Todo listo."
else echo "$fallos requisito(s) pendiente(s). Resuélvelos y vuelve a ejecutar este script."; fi
exit "$fallos"
