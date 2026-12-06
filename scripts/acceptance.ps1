#requires -Version 7.0
<#
.SYNOPSIS
Runs independent Windows acceptance stages in the bundled example only.
.DESCRIPTION
Installs pinned local tools, writes acceptance-report.txt and preserves the caller's environment.
Use -NoBootstrap to require existing Go locks and -GccBin to specify a custom MinGW bin directory.
#>
[CmdletBinding()]
param([switch]$NoBootstrap, [switch]$ApproveGoLocks, [string]$GccBin, [string]$PythonExe = 'python')
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$report = Join-Path $root 'acceptance-report.txt'
try {
    if (-not $IsWindows) { throw 'Windows PowerShell 7+ is required for this wrapper.' }
    $python = Get-Command $PythonExe -CommandType Application -ErrorAction Stop | Select-Object -First 1
    $arguments = @('-X', 'utf8', (Join-Path $PSScriptRoot 'acceptance.py'))
    if ($NoBootstrap) { $arguments += '--no-bootstrap' }
    if ($ApproveGoLocks) { $arguments += '--approve-go-locks' }
    if ($GccBin) { $arguments += @('--gcc-bin', $GccBin) }
    Set-Content -LiteralPath $report -Encoding utf8 -Value 'Starting Windows acceptance runner'
    & $python.Source @arguments
    $code = $LASTEXITCODE
    if (-not (Select-String -LiteralPath $report -Pattern '^FINAL EXIT: [012]$' -Quiet)) {
        Add-Content -LiteralPath $report -Value 'BLOCKED: runner exited without a complete report'
        Add-Content -LiteralPath $report -Value 'FINAL EXIT: 1'
        exit 1
    }
    exit $code
} catch {
    Set-Content -LiteralPath $report -Encoding utf8 -Value "BLOCKED: acceptance runner could not start: $_"
    foreach ($name in @('python','go','wails3','node','npm.cmd','tsc.cmd','gcc','git')) {
        $tool = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($tool) { Add-Content -LiteralPath $report "$name located: $($tool.Source)" }
        else { Add-Content -LiteralPath $report "$name not found" }
    }
    Add-Content -LiteralPath $report 'FINAL EXIT: 1'
    Get-Content -LiteralPath $report
    exit 1
}
