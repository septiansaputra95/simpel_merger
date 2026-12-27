@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo Build SIMPEL MERGER SIGN untuk Windows
echo ========================================

if not exist "simpel_merger_sign.py" (
    echo File simpel_merger_sign.py tidak ditemukan.
    exit /b 1
)
if not exist "requirements.txt" (
    echo File requirements.txt tidak ditemukan.
    exit /b 1
)
if not exist "logo.ico" (
    echo File logo.ico tidak ditemukan.
    exit /b 1
)

if not exist "venv_windows\Scripts\python.exe" (
    echo Membuat virtual environment Windows di .\venv_windows ...
    where py >nul 2>nul
    if not errorlevel 1 (
        py -3 -m venv venv_windows
    ) else (
        where python >nul 2>nul
        if errorlevel 1 (
            echo Python 3 tidak ditemukan. Instal Python 3 lalu jalankan kembali file ini.
            exit /b 1
        )
        python -m venv venv_windows
    )
    if errorlevel 1 (
        echo Gagal membuat virtual environment venv_windows.
        exit /b 1
    )
)

echo Memasang dependency ke venv_windows dari requirements.txt ...
"venv_windows\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 (
    echo Upgrade pip gagal.
    exit /b 1
)
"venv_windows\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Instalasi dependency gagal. Periksa koneksi internet dan requirements.txt.
    exit /b 1
)

if exist "dist\SIMPEL_MERGER_SIGN.exe" (
    echo dist\SIMPEL_MERGER_SIGN.exe sudah ada; file lama dipertahankan.
    echo Ubah nama atau pindahkan file lama secara manual sebelum build ulang.
    exit /b 1
)

set "BUILD_ID=sign_%RANDOM%_%RANDOM%"
if exist "build\%BUILD_ID%" (
    echo Folder build dengan ID %BUILD_ID% sudah ada; jalankan batch kembali.
    exit /b 1
)

echo Membuat executable Windows satu file ...
"venv_windows\Scripts\python.exe" -m PyInstaller ^
    --onefile ^
    --console ^
    --name SIMPEL_MERGER_SIGN ^
    --icon "%~dp0logo.ico" ^
    --collect-all pymupdf ^
    --distpath "%~dp0dist" ^
    --workpath "%~dp0build\%BUILD_ID%\work" ^
    --specpath "%~dp0build\%BUILD_ID%" ^
    "%~dp0simpel_merger_sign.py"
if errorlevel 1 (
    echo Build gagal. File sementara build dipertahankan untuk pemeriksaan.
    exit /b 1
)

echo.
echo Build selesai: %~dp0dist\SIMPEL_MERGER_SIGN.exe
echo Letakkan folder sign dan PDF input di sebelah executable sebelum dijalankan.
echo Hasil PDF akan dibuat di folder yang sama dengan executable.
echo ========================================
exit /b 0
