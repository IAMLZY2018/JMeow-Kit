@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ========================================
echo   JMeow Kit 多格式打包脚本
echo ========================================
echo.

REM 获取时间戳 (YYYY-MM-DD_HH-MM-SS)
for /f "tokens=1-3 delims=/ " %%a in ('date /t') do set DATE=%%a-%%b-%%c
for /f "tokens=1-3 delims=:." %%a in ('time /t') do set TIME=%%a-%%b-%%c
set TIMESTAMP=%DATE%_%TIME%

REM 创建历史目录
set HISTORY_DIR=build-history\%TIMESTAMP%
echo 打包历史目录: %HISTORY_DIR%
echo.

echo [1/4] 检查 PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo 正在安装 PyInstaller...
    pip install pyinstaller
)

echo.
echo [2/4] 打包单文件模式...
echo.
pyinstaller jmeow-kit-onefile.spec --clean --noconfirm

echo.
echo [3/4] 打包目录模式...
echo.
pyinstaller jmeow-kit-dir.spec --clean --noconfirm

echo.
echo [4/4] 保存到历史目录...
if not exist "build-history" mkdir "build-history"
if not exist "%HISTORY_DIR%" mkdir "%HISTORY_DIR%"
if not exist "%HISTORY_DIR%\onefile" mkdir "%HISTORY_DIR%\onefile"
if not exist "%HISTORY_DIR%\dir" mkdir "%HISTORY_DIR%\dir"

REM 复制单文件
if exist "dist\JMeow-Kit-Onefile.exe" (
    copy "dist\JMeow-Kit-Onefile.exe" "%HISTORY_DIR%\onefile" >nul
    echo 已保存: %HISTORY_DIR%\onefile\JMeow-Kit-Onefile.exe
)

REM 复制目录模式
if exist "dist\JMeow-Kit" (
    xcopy "dist\JMeow-Kit" "%HISTORY_DIR%\dir" /E /I /Q >nul
    echo 已保存: %HISTORY_DIR%\dir)

echo.
echo ========================================
echo 打包完成！
echo.
echo 当前输出:
echo   单文件: dist\JMeow-Kit-Onefile.exe
echo   目录:   dist\JMeow-Kitecho.
echo 历史记录: %HISTORY_DIR%
echo ========================================

pause
