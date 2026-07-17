$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectDir = Join-Path $Root "DressRental-react-main"
$ComposeFile = Join-Path $ProjectDir "docker-compose.full.yml"

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw "Comando 'docker' nao encontrado. Instale/abra o Docker Desktop e tente novamente."
}

& docker info *> $null
if ($LASTEXITCODE -ne 0) {
    throw "Docker Desktop nao esta ativo. Abra o Docker Desktop antes de parar o projeto."
}

Push-Location $ProjectDir
try {
    & docker compose -f $ComposeFile down
    if ($LASTEXITCODE -ne 0) {
        throw "Docker retornou erro $LASTEXITCODE. Abra o Docker Desktop e execute este script novamente."
    }
}
finally {
    Pop-Location
}
