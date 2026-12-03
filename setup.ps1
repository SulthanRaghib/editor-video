# Bootstrap environment lokal setelah git clone (Windows PowerShell)
param(
    [switch]$WithOptionalVenvs
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillDir = Join-Path $Root ".agents\skills\ghost-editor"

Write-Host "==> Menyiapkan direktori kerja lokal di $Root" -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path (Join-Path $Root ".cache\tmp") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $Root "result") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $Root "projects") | Out-Null

# Salin .env.example -> .env jika belum ada
$EnvFile = Join-Path $SkillDir ".env"
$EnvExample = Join-Path $SkillDir ".env.example"
if (-not (Test-Path $EnvFile) -and (Test-Path $EnvExample)) {
    Copy-Item $EnvExample $EnvFile
    Write-Host "[!] Dibuat $EnvFile dari .env.example — silakan isi GEMINI_API_KEY Anda." -ForegroundColor Yellow
}

# Set cache Python/Pip/Torch/Whisper ke dalam folder repo agar drive C: tetap lega
$env:PYTHONUTF8 = "1"
$env:TEMP = Join-Path $Root ".cache\tmp"
$env:TMP = Join-Path $Root ".cache\tmp"
$env:PIP_CACHE_DIR = Join-Path $Root ".cache\pip"
$env:UV_CACHE_DIR = Join-Path $Root ".cache\uv"
$env:HF_HOME = Join-Path $Root ".cache\huggingface"
$env:TORCH_HOME = Join-Path $Root ".cache\torch"
$env:XDG_CACHE_HOME = Join-Path $Root ".cache\xdg"

Write-Host "==> Memasang dependensi Python inti (numpy, opencv-python, pillow, openai-whisper, google-genai, yt-dlp)..." -ForegroundColor Cyan
python -m pip install --upgrade numpy opencv-python pillow openai-whisper google-genai yt-dlp

Write-Host "==> Memulihkan aset audio SFX, musik CC0, dan emoji ke library..." -ForegroundColor Cyan
python (Join-Path $SkillDir "scripts\library_restore.py")

if ($WithOptionalVenvs) {
    $GitBash = "C:\Program Files\Git\bin\bash.exe"
    if (Test-Path $GitBash) {
        $SkillPosix = ($SkillDir -replace '\\', '/') -replace '^([A-Za-z]):', { '/' + $_.Groups[1].Value.ToLower() }
        Write-Host "==> Memasang paket opsional (LUT film, caption, matte, audioQA)..." -ForegroundColor Cyan
        & $GitBash -c "bash '$SkillPosix/scripts/setup_looks.sh'"
        & $GitBash -c "bash '$SkillPosix/scripts/setup_captions.sh'"
        & $GitBash -c "bash '$SkillPosix/scripts/setup_matte.sh'"
        & $GitBash -c "bash '$SkillPosix/scripts/setup_audioqa.sh'"
    } else {
        Write-Warning "Git Bash tidak ditemukan di $GitBash; lewati setup_*.sh opsional."
    }
}

Write-Host "==> Selesai! Jalankan 'bash .agents/skills/ghost-editor/scripts/doctor.sh' di Git Bash untuk verifikasi." -ForegroundColor Green
