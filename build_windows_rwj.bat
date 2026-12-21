@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo Build SIMPEL MERGER RWJ untuk Windows
echo ========================================

if not exist "simpel_merger_rwj.py" (
    echo File simpel_merger_rwj.py tidak ditemukan.
    exit /b 1
)
if not exist "simpel_merger.py" (
    echo File simpel_merger.py tidak ditemukan. Modul ini dipakai oleh aplikasi RWJ.
    exit /b 1
)
if not exist "requirements.txt" (
    echo File requirements.txt tidak ditemukan.
    exit /b 1
)

if not exist "venv\Scripts\python.exe" (
    echo Membuat virtual environment di .\venv ...
    where py >nul 2>nul
    if not errorlevel 1 (
        py -3 -m venv venv
    ) else (
        where python >nul 2>nul
        if errorlevel 1 (
            echo Python 3 tidak ditemukan. Instal Python 3 lalu jalankan kembali file ini.
            exit /b 1
        )
        python -m venv venv
    )
    if errorlevel 1 (
        echo Gagal membuat virtual environment.
        exit /b 1
    )
)

echo Memasang dependency dari requirements.txt ...
"venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Instalasi dependency gagal. Periksa koneksi internet dan requirements.txt.
    exit /b 1
)

if not exist "logo.ico" (
    if not exist "logo.jpeg" (
        echo logo.ico dan logo.jpeg tidak ditemukan. Build memerlukan salah satunya.
        exit /b 1
    )
    echo Membuat logo.ico dari logo.jpeg ...
    "venv\Scripts\python.exe" -c "from PIL import Image; Image.open('logo.jpeg').convert('RGBA').save('logo.ico', format='ICO', sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])"
    if errorlevel 1 (
        echo Gagal membuat logo.ico.
        exit /b 1
    )
)

if exist "dist\SIMPEL_MERGER_RWJ.exe" (
    echo dist\SIMPEL_MERGER_RWJ.exe sudah ada; file tersebut tidak ditimpa.
    echo Pindahkan atau ubah nama file lama secara manual, lalu jalankan kembali.
    exit /b 1
)

set "BUILD_ID=rwj_%RANDOM%_%RANDOM%"
echo Membuat executable console dengan PyInstaller ...
"venv\Scripts\python.exe" -m PyInstaller ^
    --onefile ^
    --console ^
    --name SIMPEL_MERGER_RWJ ^
    --icon "%~dp0logo.ico" ^
    --distpath "%~dp0dist" ^
    --workpath "%~dp0build\%BUILD_ID%\work" ^
    --specpath "%~dp0build\%BUILD_ID%" ^
    "%~dp0simpel_merger_rwj.py"
if errorlevel 1 (
    echo Build gagal. File sementara build dipertahankan untuk pemeriksaan.
    exit /b 1
)

echo.
echo Build selesai: %~dp0dist\SIMPEL_MERGER_RWJ.exe
echo Jalankan executable dari folder project agar folder pasien terdeteksi di sana.
echo ========================================
exit /b 0
