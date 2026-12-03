# Stop the local PostgreSQL server used by Verdia.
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
    throw "No database cluster at $data."
}

& (Join-Path $bin "pg_ctl.exe") -D $data stop -m fast
