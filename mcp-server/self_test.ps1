# Run the smoke test and the stdio tests that call every MCP tool.
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $Root 'rag-authoring-starter/.venv/Scripts/python.exe'
if (-not (Test-Path $Python)) {
    throw "Environment not found. Run: python rag-authoring-starter/tools/env/setup_env.py"
}

& $Python (Join-Path $PSScriptRoot 'smoke_test.py')
if ($LASTEXITCODE -ne 0) { throw 'Smoke test failed.' }

& $Python (Join-Path $Root 'rag-authoring-starter/tests/test_mcp_server.py')
if ($LASTEXITCODE -ne 0) { throw 'MCP tool tests failed.' }

Write-Host '[mcp-server] self-test completed successfully.'
