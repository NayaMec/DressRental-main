param(
    [switch]$Rebuild,
    [switch]$Logs
)

$RootScript = Join-Path (Split-Path -Parent $PSScriptRoot) "run-project.ps1"

$argsToForward = @()
if ($Rebuild) {
    $argsToForward += "-Rebuild"
}
if ($Logs) {
    $argsToForward += "-Logs"
}

& $RootScript @argsToForward
