[CmdletBinding()]
param(
    [switch]$Build,
    [switch]$Detached,
    [switch]$Reset,
    [switch]$Logs
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

function Assert-Command {
    param([string]$Name)

    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Comando '$Name' nao encontrado. Instale-o e execute este script novamente."
    }
}

Assert-Command docker

if (-not (Test-Path ".env.dev")) {
    @"
DEBUG=1
SECRET_KEY=n7lcjgn0gf&186*@m1cst!3^exbs!l1jo4u43xx8ucuqe_d^l*
ALLOWED_HOSTS=*
DATABASE_URL=mysql://root:test_pass@db:3306/DressRental?sql_mode=traditional
"@ | Set-Content -Path ".env.dev" -Encoding ASCII
    Write-Host "Arquivo .env.dev criado com configuracao local de desenvolvimento."
}

$ComposeFiles = @(
    "-f", "docker-compose.yml",
    "-f", "docker-compose.full.yml"
)

if ($Reset) {
    Write-Host "Removendo containers e volumes do projeto..."
    docker compose @ComposeFiles down -v --remove-orphans
}

$UpArgs = @("compose") + $ComposeFiles + @("up")

if ($Build) {
    $UpArgs += "--build"
}

if ($Detached) {
    $UpArgs += "-d"
}

$UpArgs += @("db", "app", "frontend")

Write-Host "Subindo DressRental completo..."
Write-Host "Frontend: http://localhost:3000"
Write-Host "Backend/API: http://localhost:8000"
Write-Host "MySQL: localhost:3306"
Write-Host ""

& docker @UpArgs

if ($Detached -and $Logs) {
    docker compose @ComposeFiles logs -f db app frontend
}
