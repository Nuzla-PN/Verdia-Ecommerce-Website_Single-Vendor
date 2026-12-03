# Start the local PostgreSQL 19 server used by Verdia (port 5433).
$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$data = Join-Path $root ".pgdata"

$bin = Get-ChildItem "C:\Program Files\PostgreSQL" -Directory -ErrorAction SilentlyContinue |
    Sort-Object Name -Descending |
    ForEach-Object { Join-Path $_.FullName "bin" } |
    Where-Object { Test-Path (Join-Path $_ "pg_ctl.exe") } |
    Select-Object -First 1

if (-not $bin) {
    throw "PostgreSQL was not found in C:\Program Files\PostgreSQL."
}
if (-not (Test-Path $data)) {
    throw "No database cluster at $data. See GUIDE.md for first-time setup."
}

& (Join-Path $bin "pg_isready.exe") -h 127.0.0.1 -p 5433 | Out-Null
if ($LASTEXITCODE -eq 0) {
    Write-Host "PostgreSQL is already running on 127.0.0.1:5433."
    exit 0
}

& (Join-Path $bin "pg_ctl.exe") -D $data `
    -o "-p 5433 -c listen_addresses=127.0.0.1" `
    -l (Join-Path $root "pg.log") start

& (Join-Path $bin "pg_isready.exe") -h 127.0.0.1 -p 5433
