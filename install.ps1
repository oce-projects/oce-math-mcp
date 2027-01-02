<#
.SYNOPSIS
Installs oce-math-mcp as a command of the user, checks it and prints the configuration for an MCP client.

.DESCRIPTION
Needs git and uv. It changes nothing else, unless you ask for it with an option.

.PARAMETER Ref
A release, for example v0.68.0. Default: the latest code of main.
.PARAMETER Source
Install from a local copy of the repo.
.PARAMETER ClaudeCode
Also register the server in Claude Code, for every project.
.PARAMETER AllTools
List every tool instead of the three of the automatic mode.
.PARAMETER Uninstall
Remove the command (and the entry of Claude Code with -ClaudeCode).
#>
param(
    [string]$Ref = "",
    [string]$Source = "git+https://github.com/oce-projects/oce-math-mcp",
    [switch]$ClaudeCode,
    [switch]$AllTools,
    [switch]$Uninstall
)
$ErrorActionPreference = "Stop"

function Test-Tool([string]$Name, [string]$Address) {
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        Write-Host "$Name is missing. Install it, open a new terminal and run this again: $Address"
        exit 1
    }
}

Test-Tool "uv" "https://docs.astral.sh/uv/getting-started/installation/"

if ($Uninstall) {
    if ($ClaudeCode) { claude mcp remove oce-math --scope user }
    uv tool uninstall oce-math-mcp
    exit $LASTEXITCODE
}

Test-Tool "git" "https://git-scm.com/downloads"
$toolset = if ($AllTools) { "drawers" } else { "auto" }
$from = if ($Ref) { "$Source@$Ref" } else { $Source }

Write-Host "1/3 installing"
uv tool install --force --python ">=3.12" $from
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$folder = (uv tool dir --bin | Out-String).Trim()
$bin = (Get-ChildItem -Path $folder -Filter "oce-math-mcp*" | Select-Object -First 1).FullName

Write-Host "2/3 checking"
$report = & $bin --self-check
if ($LASTEXITCODE -ne 0) {
    $report
    Write-Host "the check failed: nothing was registered"
    exit 1
}
Write-Host "    $(& $bin --version): the check passed"

Write-Host "3/3 client"
if ($ClaudeCode) {
    claude mcp add --scope user oce-math --env "OCE_MATH_TOOLSET=$toolset" -- $bin
    exit $LASTEXITCODE
}
Write-Host "add this to the configuration of your MCP client, then restart it:"
@{ mcpServers = @{ "oce-math" = @{ command = $bin; env = @{ OCE_MATH_TOOLSET = $toolset } } } } | ConvertTo-Json -Depth 5
