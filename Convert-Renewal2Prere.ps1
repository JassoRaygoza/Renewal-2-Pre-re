<#
.SYNOPSIS
    Launches renewal2prere: converts an rAthena copy's renewal content so that
    it works on a pre-renewal server.

.DESCRIPTION
    Finds Python and starts tool/renewal2prere.py, which shows every change it
    knows how to make, lets you pick which ones to apply, asks for the
    parameters of the ones you picked, and confirms before touching anything.

    It does NOT touch the mechanics: RENEWAL stays off and the formulas stay
    pre-renewal. What gets adapted is the DATA, so that it fits inside those
    mechanics. See the README.md next to this script.

    The tool lives OUTSIDE the server: it runs from its own folder and points
    at the rAthena with -Path. It leaves no copy of itself in the server.

    Whatever db/pre-re/ already has is left alone: only what exists solely in
    renewal is imported.

    This script is just the launcher. Everything else lives in tool\, and what
    it produces (report, audit, logs) goes to reports\.

        Convert-Renewal2Prere.ps1   <- you are here
        tool\                       <- the code
        reports\                    <- the report, the audit and the logs

.PARAMETER Path
    Root of the rAthena to convert. If omitted, the program asks for it.

.PARAMETER Preset
    Starting set of changes: complete, data, classes, maps or none.

.PARAMETER Language
    Interface language: en or es. Defaults to the system's.

.PARAMETER Gitignore
    Adds the extra that stops ignoring /db/import.

.PARAMETER RenameMapCache
    Adds the extra that renames db/map_cache.dat to db/map_cache_re.dat and
    patches src/map/map.cpp, freeing db/import/map_cache.dat up as a slot for
    custom maps. CAREFUL: this is the only change under src/ and it FORCES A
    REBUILD.

.PARAMETER DryRun
    Says what it would do without writing anything.

.PARAMETER Unattended
    Asks nothing: applies the plan as given. For automation.

.EXAMPLE
    .\Convert-Renewal2Prere.ps1

.EXAMPLE
    .\Convert-Renewal2Prere.ps1 -Path "D:\rathena" -Gitignore

.EXAMPLE
    .\Convert-Renewal2Prere.ps1 -Path "D:\rathena" -Preset classes -Unattended
#>
[CmdletBinding()]
param(
    [Alias('Ruta')]
    [string]$Path,
    [ValidateSet('complete', 'data', 'classes', 'maps', 'none')]
    [string]$Preset,
    [ValidateSet('en', 'es')]
    [string]$Language,
    [switch]$Gitignore,
    [Alias('RenombrarMapCache')]
    [switch]$RenameMapCache,
    [Alias('Simular')]
    [switch]$DryRun,
    [Alias('SinConfirmar')]
    [switch]$Unattended
)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path

$py = (Get-Command python -ErrorAction SilentlyContinue)
if (-not $py) { $py = (Get-Command py -ErrorAction SilentlyContinue) }
if (-not $py) {
    Write-Host "Python was not found on PATH. Install it (3.10+) and retry." -ForegroundColor Red
    exit 1
}

$arguments = @((Join-Path $here 'tool/renewal2prere.py'))
if ($Path)           { $arguments += @('--repo', $Path.Trim('"').Trim("'").Trim()) }
if ($Preset)         { $arguments += @('--preset', $Preset) }
if ($Language)       { $arguments += @('--lang', $Language) }
if ($Gitignore)      { $arguments += @('--add', 'extra.gitignore') }
if ($RenameMapCache) { $arguments += @('--add', 'extra.mapcache') }
if ($DryRun)         { $arguments += '--dry-run' }
if ($Unattended)     { $arguments += '-y' }

# The program is interactive, so it gets the console: no redirection at all.
# ErrorActionPreference also has to come down, because in Windows PowerShell
# 5.1 with 'Stop' any line an .exe writes to stderr becomes a
# NativeCommandError and would abort the script even when all is well.
$previous = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
try {
    & $py.Source @arguments
    $code = $LASTEXITCODE
} finally {
    $ErrorActionPreference = $previous
}

# The program waits on its own when it finishes, but if Python does not even
# start -- missing, broken, blocked by an antivirus -- nobody would get to read
# why before the window closed itself.
if ($code -ne 0 -and -not $Unattended) {
    Write-Host ""
    Write-Host "  Exited with code $code." -ForegroundColor Yellow
    Write-Host "  If you did not catch what happened, look in the reports\ folder." -ForegroundColor DarkGray
    Read-Host "  Press Enter to close"
}
exit $code
