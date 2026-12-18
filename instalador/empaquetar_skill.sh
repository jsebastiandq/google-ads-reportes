#!/usr/bin/env bash
# Empaqueta la skill para subirla en Claude Desktop / claude.ai (Configuración → Capacidades → Skills).
# Uso: bash instalador/empaquetar_skill.sh   → genera dist/google-ads-reportes.zip
set -euo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$RAIZ/dist"
rm -f "$RAIZ/dist/google-ads-reportes.zip"
cd "$RAIZ/skills"
zip -rq "$RAIZ/dist/google-ads-reportes.zip" google-ads-reportes -x "*/__pycache__/*" "*.DS_Store"
echo "$RAIZ/dist/google-ads-reportes.zip"
