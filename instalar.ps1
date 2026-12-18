# Instalador del MCP de Google Ads para cada persona del equipo (Windows 10/11).
#
# Uso (en PowerShell, dentro de la carpeta del repositorio):
#   powershell -ExecutionPolicy Bypass -File .\instalar.ps1
#   powershell -ExecutionPolicy Bypass -File .\instalar.ps1 -Proyecto gl-mentoring -Mcc 4979448239 -Json C:\ruta\client_secret.json
#   powershell -ExecutionPolicy Bypass -File .\instalar.ps1 -SinLogin     (repite la configuracion sin volver a iniciar sesion)
#
# Que hace:
#   1. Instala Python 3.12 y Google Cloud SDK con winget (si faltan) y pipx.
#   2. Instala el servidor google-ads-mcp (version fija) y su configuracion de SOLO LECTURA.
#   3. Guarda GOOGLE_CLOUD_PROJECT y GOOGLE_ADS_LOGIN_CUSTOMER_ID como variables de usuario.
#   4. Inicia sesion en Google (abre el navegador) con los permisos de Google Ads.
#   5. Agrega el MCP a Claude Desktop y verifica todo.
param(
    [string]$Proyecto = "",
    [string]$Mcc = "",
    [string]$Json = "",
    [switch]$SinLogin
)

$ErrorActionPreference = "Stop"
$VersionMcp = "0.0.7"
$Raiz = Split-Path -Parent $MyInvocation.MyCommand.Path
$DirMcp = Join-Path $env:USERPROFILE ".google-ads-mcp"
$Scopes = "https://www.googleapis.com/auth/adwords,https://www.googleapis.com/auth/cloud-platform"

function Paso($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }
function Ok($t) { Write-Host "[OK] $t" -ForegroundColor Green }
function Falla($t) { Write-Host "[X] $t" -ForegroundColor Red; exit 1 }
function Preguntar($valor, $texto) {
    if ([string]::IsNullOrWhiteSpace($valor)) { $valor = Read-Host $texto }
    return $valor.Trim().Trim('"').Trim("'")
}
function Actualizar-Path {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}

# ---------- Datos ----------
Paso "Datos que te dio el administrador"
$Proyecto = Preguntar $Proyecto "ID del proyecto de Google Cloud"
$Mcc = (Preguntar $Mcc "ID del MCC de Google Ads (10 digitos)") -replace "[-\s]", ""
if ($Mcc -notmatch "^\d{10}$") { Falla "El ID del MCC debe tener 10 digitos (recibido: '$Mcc')." }
if (-not $SinLogin) {
    $Json = Preguntar $Json "Ruta del archivo JSON del cliente OAuth (puedes arrastrarlo aqui)"
    if (-not (Test-Path -LiteralPath $Json -PathType Leaf)) { Falla "No encuentro el archivo: $Json" }
    if (-not (Select-String -LiteralPath $Json -Pattern '"installed"' -Quiet)) {
        Falla "Ese JSON no es un cliente OAuth de tipo 'App de escritorio'. Pide el correcto al administrador."
    }
}
Ok "Proyecto: $Proyecto - MCC: $Mcc"

# ---------- 1. Herramientas ----------
Paso "1/5 Herramientas (Python 3.12, Google Cloud SDK, pipx)"
if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Falla "Falta winget (App Installer). Instalalo desde Microsoft Store y vuelve a ejecutar este script."
}

function Buscar-Python {
    $candidatos = @()
    if (Get-Command py -ErrorAction SilentlyContinue) {
        $prev = $ErrorActionPreference; $ErrorActionPreference = "Continue"
        try { $candidatos += (& py -3.12 -c "import sys; print(sys.executable)" 2>$null) } catch {}
        $ErrorActionPreference = $prev
    }
    $candidatos += Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\python.exe"
    $candidatos += Join-Path $env:ProgramFiles "Python312\python.exe"
    foreach ($c in $candidatos) { if ($c -and (Test-Path -LiteralPath $c)) { return $c } }
    return $null
}
$Py = Buscar-Python
if (-not $Py) {
    winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
    Actualizar-Path
    $Py = Buscar-Python
    if (-not $Py) { Falla "No se pudo instalar Python 3.12. Instalalo desde python.org y vuelve a ejecutar." }
}
Ok "Python 3.12: $Py"

function Buscar-Gcloud {
    $cmd = Get-Command gcloud.cmd -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $rutas = @(
        (Join-Path $env:LOCALAPPDATA "Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"),
        (Join-Path ${env:ProgramFiles(x86)} "Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"),
        (Join-Path $env:ProgramFiles "Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd")
    )
    foreach ($r in $rutas) { if (Test-Path -LiteralPath $r) { return $r } }
    return $null
}
$Gcloud = Buscar-Gcloud
if (-not $Gcloud) {
    Write-Host "Instalando Google Cloud SDK (puede abrir un asistente: acepta las opciones por defecto)..."
    winget install -e --id Google.CloudSDK --accept-package-agreements --accept-source-agreements
    Actualizar-Path
    $Gcloud = Buscar-Gcloud
    if (-not $Gcloud) { Falla "No se encontro gcloud. Cierra PowerShell, abrelo de nuevo y repite el instalador." }
}
Ok "gcloud: $Gcloud"

& $Py -m pip install --user --upgrade --quiet pipx
if ($LASTEXITCODE -ne 0) { Falla "No se pudo instalar pipx." }
Ok "pipx listo"

# ---------- 2. Servidor ----------
Paso "2/5 Servidor MCP de Google Ads $VersionMcp (solo lectura)"
& $Py -m pipx install --force --python $Py "google-ads-mcp==$VersionMcp" | Out-Null
if ($LASTEXITCODE -ne 0) { Falla "No se pudo instalar google-ads-mcp." }
$BinDir = (& $Py -m pipx environment --value PIPX_BIN_DIR).Trim()
$Exe = Join-Path $BinDir "google-ads-mcp.exe"
if (-not (Test-Path -LiteralPath $Exe)) { Falla "No se encontro $Exe despues de instalarlo." }
New-Item -ItemType Directory -Force -Path $DirMcp | Out-Null
Copy-Item -Force (Join-Path $Raiz "config\tools_config.yaml") (Join-Path $DirMcp "tools_config.yaml")
Ok "Servidor: $Exe"
Ok "Configuracion de solo lectura: $DirMcp\tools_config.yaml"

# ---------- 3. Variables ----------
Paso "3/5 Variables de entorno de usuario (Claude Code)"
[Environment]::SetEnvironmentVariable("GOOGLE_CLOUD_PROJECT", $Proyecto, "User")
[Environment]::SetEnvironmentVariable("GOOGLE_ADS_LOGIN_CUSTOMER_ID", $Mcc, "User")
$env:GOOGLE_CLOUD_PROJECT = $Proyecto
$env:GOOGLE_ADS_LOGIN_CUSTOMER_ID = $Mcc
Ok "GOOGLE_CLOUD_PROJECT y GOOGLE_ADS_LOGIN_CUSTOMER_ID guardadas"

# ---------- 4. Login ----------
if (-not $SinLogin) {
    Paso "4/5 Inicio de sesion con tu cuenta de Google"
    Write-Host "Se abrira el navegador. Entra con la cuenta que tiene acceso al MCC de Google Ads."
    Write-Host "Si aparece 'Google no ha verificado esta app': Configuracion avanzada -> Ir a ... (no seguro)."
    Write-Host "Marca TODAS las casillas de permisos."
    & $Gcloud auth application-default login "--scopes=$Scopes" "--client-id-file=$Json"
    if ($LASTEXITCODE -ne 0) { Falla "El inicio de sesion no se completo." }
} else {
    Paso "4/5 Inicio de sesion omitido (-SinLogin)"
}

# ---------- 5. Claude Desktop y verificacion ----------
Paso "5/5 Claude Desktop y verificacion"
& $Py (Join-Path $Raiz "instalador\configurar_claude_desktop.py") --exe $Exe --tools-config (Join-Path $DirMcp "tools_config.yaml") --proyecto $Proyecto --mcc $Mcc
if ($LASTEXITCODE -ne 0) { Falla "No se pudo configurar Claude Desktop." }

$prev = $ErrorActionPreference; $ErrorActionPreference = "Continue"
& $Gcloud auth application-default print-access-token *> $null
$codigo = $LASTEXITCODE
$ErrorActionPreference = $prev
if ($codigo -eq 0) { Ok "Sesion de Google valida" } else { Falla "La sesion de Google no es valida. Repite el instalador sin -SinLogin." }

Write-Host ""
Write-Host "Listo." -ForegroundColor Green
Write-Host " - Claude Desktop: cierralo por completo (clic derecho en el icono de la bandeja -> Quit) y abrelo de nuevo."
Write-Host "   En el chat, el icono de herramientas debe mostrar 'google-ads'."
Write-Host " - Claude Code: abre una ventana NUEVA de PowerShell y ejecuta 'claude'."
Write-Host " Prueba: `"Lista las cuentas de Google Ads del MCC`""
