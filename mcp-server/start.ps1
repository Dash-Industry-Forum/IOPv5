# Start the MCP server by hand. MCP clients normally start it themselves.
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $Root 'rag-authoring-starter/.venv/Scripts/python.exe'
if (-not (Test-Path $Python)) {
    throw "Environment not found. Run: python rag-authoring-starter/tools/env/setup_env.py"
}

& $Python (Join-Path $PSScriptRoot 'server.py')
exit $LASTEXITCODE
