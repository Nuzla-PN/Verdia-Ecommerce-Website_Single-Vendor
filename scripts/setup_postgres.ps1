# First-time setup for the local PostgreSQL 19 cluster used by Verdia.
# Safe to run again: it starts the server and only creates what is missing.
$ErrorActionPreference = "Stop"

$root  = Split-Path -Parent $PSScriptRoot
$data  = Join-Path $root ".pgdata"
$port  = 5433
$db    = "verdia_db"
$user  = "verdia_user"
$pass  = "verdia123"

$bin = Get-ChildItem "C:\Program Files\PostgreSQL" -Directory -ErrorAction SilentlyContinue |
    Sort-Object Name -Descending |
    ForEach-Object { Join-Path $_.FullName "bin" } |
    Where-Object { Test-Path (Join-Path $_ "pg_ctl.exe") } |
    Select-Object -First 1

if (-not $bin) {
    throw "PostgreSQL was not found. Install it from https://www.postgresql.org/download/windows/ and run this script again."
}

if (-not (Test-Path (Join-Path $data "PG_VERSION"))) {
    Write-Host "Creating a local PostgreSQL cluster in .pgdata ..."
    $pwfile = Join-Path $root ".pgpw.tmp"
    Set-Content -Path $pwfile -Value $pass -NoNewline
    & (Join-Path $bin "initdb.exe") -D $data -U postgres `
        --auth=scram-sha-256 --encoding=UTF8 --pwfile=$pwfile
    Remove-Item $pwfile -Force -ErrorAction SilentlyContinue
}

& (Join-Path $bin "pg_isready.exe") -h 127.0.0.1 -p $port | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Starting PostgreSQL on 127.0.0.1:$port ..."
    & (Join-Path $bin "pg_ctl.exe") -D $data `
        -o "-p $port -c listen_addresses=127.0.0.1" `
        -l (Join-Path $root "pg.log") start
}

$env:PGPASSWORD = $pass
$psql = Join-Path $bin "psql.exe"

$role = (& $psql -U postgres -h 127.0.0.1 -p $port -d postgres `
    -tAc "SELECT 1 FROM pg_roles WHERE rolname='$user'").Trim()
if ($role -ne "1") {
    Write-Host "Creating role $user ..."
    & $psql -U postgres -h 127.0.0.1 -p $port -d postgres `
        -v ON_ERROR_STOP=1 `
        -c "CREATE ROLE $user LOGIN PASSWORD '$pass' CREATEDB;" | Out-Null
}

$exists = (& $psql -U postgres -h 127.0.0.1 -p $port -d postgres `
    -tAc "SELECT 1 FROM pg_database WHERE datname='$db'").Trim()
if ($exists -ne "1") {
    Write-Host "Creating database $db ..."
    & $psql -U postgres -h 127.0.0.1 -p $port -d postgres `
        -v ON_ERROR_STOP=1 `
        -c "CREATE DATABASE $db OWNER $user;" | Out-Null
}

& $psql -U postgres -h 127.0.0.1 -p $port -d $db `
    -c "GRANT ALL ON SCHEMA public TO $user;" | Out-Null

if (-not (Test-Path (Join-Path $root ".env"))) {
    $envFile = Join-Path $root ".env"
    $envText = "DB_NAME=$db`nDB_USER=$user`nDB_PASSWORD=$pass`nDB_HOST=127.0.0.1`nDB_PORT=$port`n"
    [System.IO.File]::WriteAllText($envFile, $envText, (New-Object System.Text.UTF8Encoding($false)))
    Write-Host "Wrote .env with the local database settings."
}

Write-Host ""
Write-Host "PostgreSQL is ready on 127.0.0.1:$port (database: $db)."
Write-Host "Next: python manage.py migrate"
Write-Host "      python manage.py seed_products"
Write-Host "      python manage.py runserver"
