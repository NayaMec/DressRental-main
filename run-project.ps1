param(
    [switch]$Rebuild,
    [switch]$Logs
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectDir = Join-Path $Root "DressRental-react-main"
$ComposeFile = Join-Path $ProjectDir "docker-compose.full.yml"
$EnvFile = Join-Path $ProjectDir ".env.dev"
$EnvExample = Join-Path $ProjectDir ".env.dev.example"

function Assert-Command($Name, $InstallHint) {
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Comando '$Name' nao encontrado. $InstallHint"
    }
}

function Invoke-Docker($DockerArgs) {
    & docker @DockerArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Docker retornou erro $LASTEXITCODE. Abra o Docker Desktop e execute este script novamente."
    }
}

function Test-DockerDaemon {
    & docker info *> $null
    return $LASTEXITCODE -eq 0
}

function Start-DockerDesktop {
    $DockerDesktop = Join-Path $env:ProgramFiles "Docker\Docker\Docker Desktop.exe"
    if (Test-Path $DockerDesktop) {
        Write-Host "Docker Desktop nao esta ativo. Abrindo Docker Desktop..."
        Start-Process -FilePath $DockerDesktop -WindowStyle Hidden

        for ($i = 1; $i -le 60; $i++) {
            Start-Sleep -Seconds 2
            if (Test-DockerDaemon) {
                Write-Host "Docker Desktop pronto."
                return
            }
            Write-Host "Aguardando Docker Desktop iniciar... ($i/60)"
        }
    }

    throw "Docker Desktop nao esta ativo. Abra o Docker Desktop manualmente e execute este script novamente."
}

Assert-Command "docker" "Instale/abra o Docker Desktop e tente novamente."

Invoke-Docker @("compose", "version")

if (-not (Test-DockerDaemon)) {
    Start-DockerDesktop
}

if (-not (Test-Path $EnvFile)) {
    Copy-Item -LiteralPath $EnvExample -Destination $EnvFile
    Write-Host "Criado arquivo de ambiente: $EnvFile"
}

Push-Location $ProjectDir
try {
    $args = @("compose", "-f", $ComposeFile, "up", "-d")
    if ($Rebuild) {
        $args += "--build"
    }

    Write-Host "Subindo DressRental completo com Docker Compose..."
    Invoke-Docker $args

    Write-Host ""
    Write-Host "Projeto rodando:"
    Write-Host "  Frontend: http://localhost:3000"
    Write-Host "  Backend:  http://localhost:8000"
    Write-Host "  Admin:    http://localhost:8000/admin"
    Write-Host ""
    Write-Host "Login de desenvolvimento: admin / admin"
    Write-Host ""
    Write-Host "Comandos uteis:"
    Write-Host "  Ver logs:       docker compose -f DressRental-react-main/docker-compose.full.yml logs -f"
    Write-Host "  Parar projeto:  .\stop-project.ps1"

    if ($Logs) {
        Invoke-Docker @("compose", "-f", $ComposeFile, "logs", "-f")
    }
}
finally {
    Pop-Location
}
