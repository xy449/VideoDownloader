#Requires -Version 5.1
<#
.SYNOPSIS
  打包轻量 VideoDownloader.exe，并将 runtime 放在 dist/runtime（体积更小）
#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$Root = Split-Path -Parent $PSScriptRoot
$Bundle = Join-Path $Root 'runtime'
$App = Join-Path $Root 'app'
$Dist = Join-Path $Root 'dist'

function Write-Step([string]$Msg) { Write-Host "`n==> $Msg" -ForegroundColor Cyan }

function Download-File([string]$Url, [string]$Dest) {
    Write-Host "  download: $Url"
    Invoke-WebRequest -Uri $Url -OutFile $Dest -UseBasicParsing
}

function Ensure-Dir([string]$Path) {
    New-Item -ItemType Directory -Force -Path $Path | Out-Null
}

Write-Step '准备 runtime（ffmpeg essentials，体积更小）'
if (Test-Path $Bundle) { Remove-Item $Bundle -Recurse -Force }
Ensure-Dir $Bundle

$nodeZip = Join-Path $env:TEMP 'node-win-x64.zip'
Download-File 'https://nodejs.org/dist/v22.17.0/node-v22.17.0-win-x64.zip' $nodeZip
$nodeExtract = Join-Path $env:TEMP 'node-extract'
if (Test-Path $nodeExtract) { Remove-Item $nodeExtract -Recurse -Force }
Expand-Archive -Path $nodeZip -DestinationPath $nodeExtract -Force
$nodeTarget = Join-Path $Bundle 'node'
if (Test-Path $nodeTarget) { Remove-Item $nodeTarget -Recurse -Force }
Ensure-Dir $nodeTarget
Copy-Item (Join-Path $nodeExtract 'node-v22.17.0-win-x64\*') $nodeTarget -Recurse -Force

$ffZip = Join-Path $env:TEMP 'ffmpeg-essentials.zip'
Download-File 'https://github.com/GyanD/codexffmpeg/releases/download/8.1.2/ffmpeg-8.1.2-essentials_build.zip' $ffZip
$ffExtract = Join-Path $env:TEMP 'ffmpeg-extract'
if (Test-Path $ffExtract) { Remove-Item $ffExtract -Recurse -Force }
Expand-Archive -Path $ffZip -DestinationPath $ffExtract -Force
$ffTarget = Join-Path $Bundle 'ffmpeg'
if (Test-Path $ffTarget) { Remove-Item $ffTarget -Recurse -Force }
Ensure-Dir $ffTarget
Copy-Item (Join-Path $ffExtract 'ffmpeg-8.1.2-essentials_build\*') $ffTarget -Recurse -Force

Download-File 'https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe' (Join-Path $Bundle 'yt-dlp.exe')

function Slim-Runtime([string]$Rt) {
    Remove-Item (Join-Path $Rt 'ffmpeg\bin/ffplay.exe') -Force -ErrorAction SilentlyContinue
    Remove-Item (Join-Path $Rt 'ffmpeg\bin/ffprobe.exe') -Force -ErrorAction SilentlyContinue
    Remove-Item (Join-Path $Rt 'ffmpeg/doc') -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item (Join-Path $Rt 'ffmpeg/presets') -Recurse -Force -ErrorAction SilentlyContinue

    $nodeDir = Join-Path $Rt 'node'
    $nodeExe = Join-Path $nodeDir 'node.exe'
    if (Test-Path $nodeExe) {
        $slim = Join-Path $Rt '_node_slim'
        if (Test-Path $slim) { Remove-Item $slim -Recurse -Force }
        New-Item -ItemType Directory -Force -Path $slim | Out-Null
        Copy-Item $nodeExe (Join-Path $slim 'node.exe') -Force
        Remove-Item $nodeDir -Recurse -Force
        Rename-Item $slim (Split-Path $nodeDir -Leaf)
    }
}

Slim-Runtime $Bundle

Write-Step '安装 PyInstaller'
python -m pip install -U pyinstaller | Out-Host

Write-Step '打包轻量 VideoDownloader.exe（不含 runtime）'
Ensure-Dir $Dist
Get-ChildItem $Dist -Force -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Ensure-Dir $Dist

$mainPy = Join-Path $App 'main.py'
python -m PyInstaller @(
    '--noconfirm', '--onefile', '--console',
    '--name', 'VideoDownloader',
    '--distpath', $Dist,
    '--workpath', (Join-Path $Root 'build'),
    '--specpath', $App,
    $mainPy
)
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed: $LASTEXITCODE" }

Write-Step '复制 runtime 到 dist/runtime'
$distRuntime = Join-Path $Dist 'runtime'
if (Test-Path $distRuntime) { Remove-Item $distRuntime -Recurse -Force }
Copy-Item $Bundle $distRuntime -Recurse -Force

$manual = Join-Path $Root '使用说明.txt'
$urlsExample = Join-Path $Root 'urls.example.txt'
Copy-Item $manual $Dist -Force
if (Test-Path $urlsExample) { Copy-Item $urlsExample $Dist -Force }

$exe = Join-Path $Dist 'VideoDownloader.exe'
$zip = Join-Path $Dist 'VideoDownloader-portable.zip'
if (Test-Path $zip) { Remove-Item $zip -Force }
$zipItems = @($exe, $distRuntime, (Join-Path $Dist '使用说明.txt'))
if (Test-Path (Join-Path $Dist 'urls.example.txt')) {
    $zipItems += (Join-Path $Dist 'urls.example.txt')
}
Compress-Archive -Path $zipItems -DestinationPath $zip -Force

$exeMb = [math]::Round((Get-Item $exe).Length / 1MB, 1)
$rtMb = [math]::Round((Get-ChildItem $distRuntime -Recurse -File | Measure-Object Length -Sum).Sum / 1MB, 1)
$zipMb = [math]::Round((Get-Item $zip).Length / 1MB, 1)

Write-Host ""
Write-Host "[ OK ] exe:     $exe (${exeMb} MB)" -ForegroundColor Green
Write-Host "[ OK ] runtime: $distRuntime (${rtMb} MB)" -ForegroundColor Green
Write-Host "[ OK ] zip:     $zip (${zipMb} MB)" -ForegroundColor Green
Write-Host ""
Write-Host "分享建议:" -ForegroundColor Yellow
Write-Host "  1) 离线免下载: 发 VideoDownloader-portable.zip（解压即用）" -ForegroundColor Yellow
Write-Host "  2) 最小体积:   只发 VideoDownloader.exe（首次运行自动下载 runtime）" -ForegroundColor Yellow
Write-Host "视频默认保存在 exe 同目录 output/hq/" -ForegroundColor Yellow
Write-Host "GitHub 发布: 上传 dist/VideoDownloader-portable.zip 至 Releases" -ForegroundColor Yellow
Write-Host "详见 docs/RELEASE.md" -ForegroundColor Yellow
