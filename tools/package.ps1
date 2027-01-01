# Package a fresh, portable Windows build. Never read the player's data folder.
param([switch]$SkipBuild)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
if (!$SkipBuild) {
    cmd /c "tools\build.bat Release"
    if ($LASTEXITCODE -ne 0) { throw 'Release build failed' }
}

$bin = Join-Path $root 'build\win-Release'
python -I tools/check_runtime_build.py "$bin\HeyYouPikachuRecompiled.exe"
if ($LASTEXITCODE -ne 0) { throw 'Expected a local runtime compiler build' }
$stage = Join-Path $root ("build\dist\" + [guid]::NewGuid().ToString('N'))
$model = 'data\models\zipformer'
New-Item -ItemType Directory -Force (Join-Path $stage $model) | Out-Null
foreach ($f in 'HeyYouPikachuRecompiled.exe', 'SDL2.dll', 'dxil.dll', 'dxcompiler.dll',
               'sherpa-onnx-c-api.dll', 'onnxruntime.dll') {
    Copy-Item -LiteralPath (Join-Path $bin $f) $stage
}
$crt = $env:HYP_CRT_DIR
if (!$crt) {
    $vs = [Environment]::GetFolderPath('ProgramFilesX86')
    $crt = Get-ChildItem "$vs\Microsoft Visual Studio\2022\*\VC\Redist\MSVC\*\x64\Microsoft.VC143.CRT" -Directory |
        Sort-Object { [version]$_.Parent.Parent.Name } -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (!$crt) { throw 'Set HYP_CRT_DIR to a Microsoft.VC143.CRT x64 redistributable folder' }
foreach ($file in 'msvcp140.dll','msvcp140_1.dll','msvcp140_atomic_wait.dll','vcruntime140.dll','vcruntime140_1.dll') {
    Copy-Item -LiteralPath (Join-Path $crt $file) $stage
}
Copy-Item 'PLAYING.md','COPYING','src\vru\zipformer\licenses\*.txt' $stage
foreach ($file in (Get-Content tools/voice-files.txt)) {
    Copy-Item -LiteralPath "$bin\$model\$file" "$stage\$model"
}

$zip = Join-Path $root 'build\dist\HeyYouPikachuRecompiled-win64.zip'
Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $zip -Force
"packaged: $zip ($([math]::Round((Get-Item $zip).Length / 1MB, 1)) MB)"
