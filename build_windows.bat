@echo off
setlocal
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo Virtual environment not found at .\venv
    echo Create it with: py -m venv venv
    exit /b 1
)
if not exist "logo.ico" (
    echo Required icon logo.ico was not found.
    exit /b 1
)
if exist "dist\SIMPEL_MERGER.exe" (
    echo dist\SIMPEL_MERGER.exe already exists; preserving it.
    exit /b 1
)
if exist "build\SIMPEL_MERGER.spec" (
    echo Existing PyInstaller spec found; preserving previous build files.
    exit /b 1
)
if exist "build\SIMPEL_MERGER" (
    echo Existing PyInstaller work directory found; preserving previous build files.
    exit /b 1
)

"venv\Scripts\python.exe" -m PyInstaller ^
    --onefile ^
    --console ^
    --name SIMPEL_MERGER ^
    --icon "%~dp0logo.ico" ^
    --distpath "%~dp0dist" ^
    --workpath "%~dp0build" ^
    --specpath "%~dp0build" ^
    "%~dp0simpel_merger.py"

exit /b %errorlevel%
