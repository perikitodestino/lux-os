$ErrorActionPreference = 'Stop'
$rustBin = Join-Path $env:USERPROFILE '.cargo/bin'
$rustup = Join-Path $rustBin 'rustup.exe'
$cargo = Join-Path $rustBin 'cargo.exe'

Push-Location -LiteralPath $PSScriptRoot
$previousPath = $env:PATH
try {
    $compiler = & $rustup which rustc
    if ($LASTEXITCODE -ne 0) { throw "No se encontró el compilador de Rust." }
    $toolchain = Split-Path -Parent (Split-Path -Parent $compiler)
    $mingwBin = Join-Path $toolchain 'lib/rustlib/x86_64-pc-windows-gnu/bin/self-contained'
    if (Test-Path -LiteralPath $mingwBin) {
        $env:PATH = "$(Join-Path $PSScriptRoot '.build-tools/mingw64/bin');$mingwBin;$previousPath"
    }
    & $cargo build --release --locked --jobs 6
    if ($LASTEXITCODE -ne 0) { throw "La compilación de Lux Voz falló." }
    Copy-Item -LiteralPath 'target/release/lux-voz.exe' -Destination 'Lux Voz.exe'
} finally {
    $env:PATH = $previousPath
    Pop-Location
}