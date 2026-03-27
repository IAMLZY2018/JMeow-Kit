@echo off
setlocal enabledelayedexpansion

echo.
echo ========================================
echo   JMeowKit - Build Script
echo ========================================
echo.
echo Mode: Single EXE
echo Version: 1.0.0
echo.

set TIMESTAMP=%date:~0,10%_%time:~0,2%-%time:~3,2%-%time:~6,2%
set TIMESTAMP=%TIMESTAMP: =0%
set HISTORY_DIR=build-history\%TIMESTAMP%

echo Build history: %HISTORY_DIR%
echo.

echo [1/5] Checking PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

echo.
echo [2/5] Cleaning dist directory...
if exist "dist" (
    rmdir /s /q "dist"
    echo Dist directory cleaned
) else (
    echo Dist directory not found
)

echo.
echo [3/5] Cleaning build directory...
if exist "build" (
    rmdir /s /q "build"
    echo Build directory cleaned
) else (
    echo Build directory not found
)

echo.
echo [4/5] Building single EXE...
echo.
pyinstaller jmeow-kit-onefile.spec --clean --noconfirm

if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    pause
    exit /b 1
)

echo.
echo [5/5] Saving to history...
if not exist "build-history" mkdir "build-history"
if not exist "%HISTORY_DIR%" mkdir "%HISTORY_DIR%"
if not exist "%HISTORY_DIR%\dist" mkdir "%HISTORY_DIR%\dist"

if exist "dist" (
    xcopy "dist" "%HISTORY_DIR%\dist" /E /I /Q >nul
    echo Saved to: %HISTORY_DIR%\dist
)

echo.
echo ========================================
echo Build Complete!
echo ========================================
echo.
echo Output: dist\JMeowKit-1.0.0.exe
echo.
echo History: %HISTORY_DIR%
echo.

pause
